from datetime import datetime
from typing import Tuple, List, Optional
from src.core.database import db
from src.core.sitios_historicos.models import SitioHistorico
from src.core.ciudades.models import Ciudad
from src.core.provincias.models import Provincia
from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag
from src.core.tags.models import Tag
from src.core.reseñas.models import Reseña
from sqlalchemy import or_, and_, func
from geoalchemy2 import WKTElement
from geoalchemy2.functions import ST_DWithin
from typing import Optional, List, Tuple


def search_sitios_api_advance(
    texto: Optional[str] = None,
    ciudad: Optional[str] = None,
    provincia: Optional[str] = None,
    tags: Optional[List[str]] = None,
    estado_conservacion: Optional[List[str]] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    radius_km: Optional[float] = None,
    order_by: str = "fecha_registro",
    order_dir: str = "desc",
    page: int = 1,
    page_size: int = 25,
):
    """
    Búsqueda avanzada de sitios históricos con múltiples filtros y búsqueda geoespacial.

    Parámetros:
    - texto: Búsqueda general en nombre, descripción, ciudad, provincia y tags (OR)
    - ciudad: Filtro exacto por ciudad específica
    - provincia: Filtro exacto por provincia específica
    - tags: Lista de tags - devuelve sitios que tengan AL MENOS UNO de los tags (OR)
    - estado_conservacion: Lista de estados (Bueno, Regular, Malo) - OR entre ellos
    - lat/lng/radius_km: Búsqueda geoespacial por coordenadas y radio en km
    - order_by: fecha_registro, nombre, rating
    - order_dir: asc o desc
    - page/page_size: Paginación

    Retorna: (lista_sitios, total_count)
    """

    # Query base - solo sitios no eliminados
    query = db.session.query(SitioHistorico).filter(SitioHistorico.eliminado == False)

    # 1. BÚSQUEDA GENERAL POR TEXTO (OR entre campos)
    if texto:
        texto_like = f"%{texto.strip()}%"

        # Joins necesarios para buscar en ciudad, provincia y tags
        query = (
            query.outerjoin(SitioHistorico.ciudad)
            .outerjoin(Ciudad.provincia)
            .outerjoin(SitioHistorico.sitio_compuesto_por_tag)
            .outerjoin(Sitio_compuesto_por_tag.tag)
        )

        # OR entre nombre, descripción, ciudad, provincia y tags
        query = query.filter(
            or_(
                SitioHistorico.nombre.ilike(texto_like),
                SitioHistorico.descripcion_breve.ilike(texto_like),
                Ciudad.nombre.ilike(texto_like),
                Provincia.nombre.ilike(texto_like),
                Tag.nombre.ilike(texto_like),
            )
        )

    # 2. FILTRO POR CIUDAD ESPECÍFICA
    if ciudad:
        query = query.join(SitioHistorico.ciudad).filter(
            Ciudad.nombre.ilike(f"%{ciudad.strip()}%")
        )

    # 3. FILTRO POR PROVINCIA ESPECÍFICA
    if provincia:
        query = (
            query.join(SitioHistorico.ciudad)
            .join(Ciudad.provincia)
            .filter(Provincia.nombre.ilike(f"%{provincia.strip()}%"))
        )

    # 4. FILTRO POR TAGS (OR - que tenga AL MENOS UNO de los tags)
    if tags and len(tags) > 0:
        # Limpiar nombres de tags
        tags_limpios = [tag.strip() for tag in tags if tag.strip()]

        if tags_limpios:
            # Subquery que encuentra sitios con CUALQUIERA de los tags (OR)
            subquery = (
                db.session.query(SitioHistorico.id)
                .join(SitioHistorico.sitio_compuesto_por_tag)
                .join(Sitio_compuesto_por_tag.tag)
                .filter(Tag.nombre.in_(tags_limpios))
            )

            query = query.filter(SitioHistorico.id.in_(subquery))

    # 5. FILTRO POR ESTADO DE CONSERVACIÓN (OR entre estados)
    if estado_conservacion:
        print(f"\n=== DEBUG ESTADO CONSERVACION ===")
        print(f"Tipo recibido: {type(estado_conservacion)}")
        print(f"Valor recibido: {repr(estado_conservacion)}")
        
        # Asegurar que sea una lista
        if not isinstance(estado_conservacion, (list, tuple)):
            estado_conservacion = [estado_conservacion]
        
        print(f"Después de conversión a lista: {repr(estado_conservacion)}")
        
        # Filtrar y limpiar estados válidos
        estados_validos = [
            str(estado).strip()
            for estado in estado_conservacion
            if estado and str(estado).strip() in ["Bueno", "Regular", "Malo"]
        ]
        
        print(f"Estados válidos finales: {repr(estados_validos)}")
        
        if estados_validos:
            # Aplicar filtros uno por uno sin usar in_() ni or_()
            # Esto fuerza a SQLAlchemy a generar: (col = 'X' OR col = 'Y')
            if len(estados_validos) == 1:
                query = query.filter(SitioHistorico.estado_conservacion == estados_validos[0])
            else:
                # Construir la condición OR manualmente sin usar helpers
                from sqlalchemy.sql import expression
                condicion = None
                for estado in estados_validos:
                    comparacion = (SitioHistorico.estado_conservacion == estado)
                    if condicion is None:
                        condicion = comparacion
                    else:
                        condicion = expression.or_(condicion, comparacion)
                query = query.filter(condicion)
            
            print(f"Filtro aplicado exitosamente")
            print(f"=== FIN DEBUG ===")

    # 6. BÚSQUEDA GEOESPACIAL (dentro del radio)
    if lat is not None and lng is not None and radius_km is not None:
        try:
            # Crear punto de referencia (lon lat)
            punto_referencia = WKTElement(f"POINT({lng} {lat})", srid=4326)

            # ST_DWithin en geometrías con SRID=4326 usa unidades en grados.
            # Para trabajar en metros (necesario cuando el frontend envía radius_km)
            # usamos ST_DistanceSphere que devuelve distancia en metros aproximada
            # entre dos geometrías lon/lat. Si ST_DistanceSphere no está disponible,
            # se intenta con ST_DWithin sobre geography.
            radius_m = float(radius_km) * 1000.0

            # Log: contar antes del filtro para diagnóstico
            try:
                total_before_geo = query.distinct().count()
            except Exception:
                total_before_geo = None
            print(
                f"Geo search: lat={lat}, lng={lng}, radius_m={radius_m}, total_before_geo={total_before_geo}"
            )

            used_filter = False
            try:
                # Preferimos ST_DistanceSphere para comparar en metros
                query = query.filter(
                    func.ST_DistanceSphere(SitioHistorico.location, punto_referencia)
                    <= radius_m
                )
                used_filter = True
            except Exception as e1:
                print(f"ST_DistanceSphere not available or failed: {e1}")
                # Fallback: intentar ST_DWithin con cast a geography
                try:
                    from sqlalchemy import cast
                    from geoalchemy2.types import Geography

                    query = query.filter(
                        func.ST_DWithin(
                            cast(SitioHistorico.location, Geography()),
                            cast(punto_referencia, Geography()),
                            radius_m,
                        )
                    )
                    used_filter = True
                except Exception as e2:
                    print(f"Fallback ST_DWithin(geography) failed: {e2}")

            # Log: contar después del filtro y mostrar algunos ejemplos
            try:
                total_after_geo = query.distinct().count()
            except Exception:
                total_after_geo = None
            print(
                f"Geo filter applied={used_filter}, total_after_geo={total_after_geo}"
            )

            try:
                examples = (
                    query.with_entities(SitioHistorico.id, SitioHistorico.nombre)
                    .limit(10)
                    .all()
                )
                print(f"Geo sample IDs/names: {examples}")
            except Exception:
                pass

        except Exception as e:
            print(f"Error en búsqueda geoespacial: {e}")

    # 7. CONTAR TOTAL (antes de aplicar paginación)
    total = query.distinct().count()


    # 8. ORDENAMIENTO (incluye rating calculado por subconsulta)
    order_map = {
        "fecha_registro": SitioHistorico.fecha_registro,
        "nombre": SitioHistorico.nombre,
    }

    if order_by in ("rating", "ranking"):
        avg_rating_subq = (
            db.session.query(
                Reseña.id_sitio.label("sitio_id"),
                func.avg(Reseña.puntuacion).label("rating")
            )
            .filter(Reseña.aprobada == True, Reseña.borrado == False)
            .group_by(Reseña.id_sitio)
            .subquery()
        )
        query = query.outerjoin(avg_rating_subq, SitioHistorico.id == avg_rating_subq.c.sitio_id)
        rating_col = avg_rating_subq.c.rating
        # Seleccionamos explícitamente el rating del subquery junto al sitio
        query = query.add_columns(rating_col)
        if order_dir == "asc":
            query = query.order_by(rating_col.asc().nullsfirst())
        else:
            query = query.order_by(rating_col.desc().nullslast())
    elif order_by in order_map:
        column = order_map[order_by]
        if order_dir == "asc":
            query = query.order_by(column.asc())
        else:
            query = query.order_by(column.desc())

    # 9. PAGINACIÓN
    if page_size and page_size > 0:
        offset = (page - 1) * page_size
        query = query.distinct().limit(page_size).offset(offset)

    # 10. EJECUTAR QUERY Y RETORNAR
    sitios = query.all()
    for sitio in sitios:
        _ = list(getattr(sitio, "sitio_compuesto_por_tag", []))
        sitio.tags = [
            sct.tag.nombre
            for sct in getattr(sitio, "sitio_compuesto_por_tag", [])
            if getattr(sct, "tag", None)
        ]
        # Print temporal para depuración del rating del subquery
        try:
            print(f"Sitio: {sitio.id} - {sitio.nombre} | rating subquery: {getattr(sitio, 'rating', None)}")
        except Exception as e:
            print(f"Error mostrando rating para sitio {sitio.id}: {e}")
    return sitios, total


def search_sitios(
    texto: Optional[str] = None,
    ciudad: Optional[str] = None,
    provincia: Optional[str] = None,
    categorias: Optional[List[str]] = None,
    tags: Optional[List[str]] = None,
    estado_conservacion: Optional[str] = None,
    fecha_registro: Optional[Tuple[Optional[datetime], Optional[datetime]]] = None,
    visible: Optional[bool] = None,
    order_by: str = "fecha_registro",
    order_dir: str = "desc",
    page: int = 1,
    page_size: int = 25,
    tag: Optional[str] = None,
    lat: Optional[float] = None,
    long: Optional[float] = None,
    radius_km: Optional[float] = None,
) -> List[SitioHistorico]:
    """Esta función aplica diferentes filtros de busqueda a la hora de traer los
    sitios disponibles en la aplicación"""
    query = db.session.query(SitioHistorico).filter(SitioHistorico.eliminado == False)
    # Búsqueda por texto (nombre o descripción breve)
    if texto:
        query = query.filter(
            or_(
                SitioHistorico.nombre.ilike(f"%{texto.strip()}%"),
                SitioHistorico.descripcion_breve.ilike(f"%{texto.strip()}%"),
            )
        )

    if ciudad:
        query = query.join(SitioHistorico.ciudad).filter(
            Ciudad.nombre.ilike(f"%{ciudad.strip()}%")
        )
    if provincia:
        query = query.filter(SitioHistorico.provincia.ilike(f"%{provincia.strip()}%"))

    categorias_filtradas = [c for c in categorias if c.strip()] if categorias else []
    if categorias_filtradas:
        query = query.join(SitioHistorico.categorias_asociadas).filter(
            SitioSeComponeCategoria.categoria_nombre.in_(categorias_filtradas)
        )

    # Filtro por tags (lista de nombres) - OR: al menos uno
    if tags and len(tags) > 0:
        tags_limpios = [t.strip() for t in tags if t and str(t).strip()]
        if tags_limpios:
            from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag
            from src.core.tags.models import Tag

            # join and filter by tag names
            query = (
                query.join(SitioHistorico.sitio_compuesto_por_tag)
                .join(Sitio_compuesto_por_tag.tag)
                .filter(Tag.nombre.in_(tags_limpios))
            )

    # Filtro por tag id (legacy single tag param)
    if tag and str(tag).strip():
        from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag

        query = query.join(SitioHistorico.sitio_compuesto_por_tag).filter(
            Sitio_compuesto_por_tag.tag_id == tag
        )

    if estado_conservacion:
        query = query.filter(SitioHistorico.estado_conservacion == estado_conservacion)
    if fecha_registro:
        desde, hasta = fecha_registro
        if desde:
            query = query.filter(SitioHistorico.fecha_registro >= desde)
        if hasta:
            query = query.filter(SitioHistorico.fecha_registro <= hasta)
    if visible is True:
        query = query.filter(SitioHistorico.visible == True)
    elif visible is False:
        query = query.filter(SitioHistorico.visible == False)
    # si visible es None → no filtra

    # Búsqueda geoespacial (si se proveyeron lat/long/radius)
    if lat is not None and long is not None and radius_km is not None:
        try:
            # ST_DWithin expects distance in meters when using geography; convert km->meters
            radius_m = float(radius_km) * 1000.0
            point = WKTElement(f"POINT({long} {lat})", srid=4326)
            # Use ST_DWithin on geometries; depending on DB setup this may need geography casts.
            query = query.filter(
                func.ST_DWithin(SitioHistorico.location, point, radius_m)
            )
        except Exception:
            # Si la función espacial no está disponible, ignoramos el filtro y continuamos
            pass

    total = query.count()

    # Orden dinámico
    order_map = {
        "fecha_registro": SitioHistorico.fecha_registro,
        "nombre": SitioHistorico.nombre,
        "ciudad": Ciudad.nombre,
    }

    if order_by in order_map:
        column = order_map[order_by]
        if order_by == "ciudad" and not ciudad:
            query = query.join(SitioHistorico.ciudad)
        query = query.order_by(column.asc() if order_dir == "asc" else column.desc())

    # Paginación
    if page_size:  # Solo aplico limit/offset si page_size > 0
        query = query.limit(page_size).offset((page - 1) * page_size)
    # Si se ordena por rating, query.all() devuelve lista de tuplas (SitioHistorico, rating)
    resultados = query.all()
    sitios = []
    for res in resultados:
        if order_by in ("rating", "ranking"):
            sitio, rating_subquery = res
        else:
            sitio = res
            rating_subquery = None
        _ = list(getattr(sitio, "sitio_compuesto_por_tag", []))
        sitio.tags = [
            sct.tag.nombre
            for sct in getattr(sitio, "sitio_compuesto_por_tag", [])
            if getattr(sct, "tag", None)
        ]
        # Sobrescribimos el rating del sitio con el del subquery si corresponde
        sitio._rating_subquery = float(rating_subquery) if rating_subquery is not None else None
        sitios.append(sitio)
    return sitios, total


def search_sitios_api(
    texto: Optional[str] = None,
    ciudad: Optional[str] = None,
    tags: Optional[List[str]] = None,
    estado_conservacion: Optional[List[str]] = None,
    order_by: str = "fecha_registro",
    order_dir: str = "desc",
    page: int = 1,
    page_size: int = 25,
):
    """Búsqueda que aplica un OR entre nombre/descripcion, ciudad y tag.
    Devuelve tuplas (lista_de_sitios, total) con paginación. Esta función
    reemplaza la versión anterior que usaba categorías en el OR — ahora se
    centra en tags (etiquetas) como pediste.
    """
    query = db.session.query(SitioHistorico).filter(SitioHistorico.eliminado == False)

    if texto:
        t = f"%{texto.strip()}%"
        # Importar models necesarios para joins
        from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag
        from src.core.tags.models import Tag

        # Hacemos outer joins para poder filtrar por ciudad/tag en el OR
        query = query.outerjoin(SitioHistorico.ciudad)
        query = query.outerjoin(SitioHistorico.sitio_compuesto_por_tag).outerjoin(
            Sitio_compuesto_por_tag.tag
        )

        query = query.filter(
            or_(
                SitioHistorico.nombre.ilike(t),
                SitioHistorico.descripcion_breve.ilike(t),
                Ciudad.nombre.ilike(t),
                Tag.nombre.ilike(t),
            )
        )

    # Filtro por ciudad (si se especifica como filtro exacto)
    if ciudad:
        # Aseguramos el join con ciudad y filtramos por su nombre
        query = query.join(SitioHistorico.ciudad).filter(
            Ciudad.nombre.ilike(f"%{ciudad.strip()}%")
        )

    # Si se pasaron tags explícitos como lista, aplicamos filtro por tag names
    if tags:
        from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag
        from src.core.tags.models import Tag

        query = (
            query.join(SitioHistorico.sitio_compuesto_por_tag)
            .join(Sitio_compuesto_por_tag.tag)
            .filter(Tag.nombre.in_(tags))
        )

    # Filtro por estado de conservación (OR entre estados)
    if estado_conservacion:
        print(f"\n=== DEBUG ESTADO CONSERVACION (search_sitios_api) ===")
        print(f"Tipo recibido: {type(estado_conservacion)}")
        print(f"Valor recibido: {repr(estado_conservacion)}")
        
        # Asegurar que sea una lista
        if not isinstance(estado_conservacion, (list, tuple)):
            estado_conservacion = [estado_conservacion]
        
        print(f"Después de conversión a lista: {repr(estado_conservacion)}")
        
        # Filtrar y limpiar estados válidos
        estados_validos = [
            str(estado).strip()
            for estado in estado_conservacion
            if estado and str(estado).strip() in ["Bueno", "Regular", "Malo"]
        ]
        
        print(f"Estados válidos finales: {repr(estados_validos)}")
        
        if estados_validos:
            # Aplicar filtros uno por uno sin usar in_() ni or_()
            # Esto fuerza a SQLAlchemy a generar: (col = 'X' OR col = 'Y')
            if len(estados_validos) == 1:
                query = query.filter(SitioHistorico.estado_conservacion == estados_validos[0])
            else:
                # Construir la condición OR manualmente sin usar helpers
                from sqlalchemy.sql import expression
                condicion = None
                for estado in estados_validos:
                    comparacion = (SitioHistorico.estado_conservacion == estado)
                    if condicion is None:
                        condicion = comparacion
                    else:
                        condicion = expression.or_(condicion, comparacion)
                query = query.filter(condicion)
            
            print(f"Filtro aplicado exitosamente")
            print(f"=== FIN DEBUG ===")

    total = query.distinct().count()

    # Orden dinámico (reutilizamos el mismo map que en search_sitios)
    order_map = {
        "fecha_registro": SitioHistorico.fecha_registro,
        "nombre": SitioHistorico.nombre,
        "ciudad": Ciudad.nombre,
        # "rating" eliminado: el ordenamiento por rating se maneja solo por subconsulta
    }

    if order_by in order_map:
        column = order_map[order_by]
        if order_by == "ciudad":
            query = query.join(SitioHistorico.ciudad)
        query = query.order_by(column.asc() if order_dir == "asc" else column.desc())

    # Paginación y distinct para evitar duplicados por los joins
    if page_size:
        query = query.distinct().limit(page_size).offset((page - 1) * page_size)

    return query.all(), total


def create_sitio(sitio: SitioHistorico) -> Tuple[bool, str, Optional[SitioHistorico]]:
    try:
        db.session.add(sitio)
        db.session.commit()
        db.session.refresh(sitio)
        return True, "Sitio histórico creado.", sitio
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def get_sitio(sitio_id: int) -> Optional[SitioHistorico]:
    return (
        db.session.query(SitioHistorico).filter(SitioHistorico.id == sitio_id).first()
    )


def get_sitio_by_name(nombre: str) -> Optional[SitioHistorico]:
    return (
        db.session.query(SitioHistorico).filter(SitioHistorico.nombre == nombre).first()
    )


def update_sitio(sitio: SitioHistorico) -> Tuple[bool, str]:
    try:
        db.session.commit()
        return True, "Sitio histórico actualizado."
    except Exception as e:
        db.session.rollback()
        return False, f"Error al actualizar: {e}"


def delete_sitio(sitio: SitioHistorico) -> bool:
    try:
        sitio.eliminado = True
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False
