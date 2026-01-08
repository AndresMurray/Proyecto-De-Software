from src.core.database import db
from src.core.reseñas.models import Reseña
from typing import Tuple, List, Optional, Union
from src.core.EstadoResenia import EstadoResenia
from datetime import datetime
from sqlalchemy import func, or_, and_


def get_reseña_by_id(reseña_id: int):
    """
    Obtener reseña por id.
    Devuelve None si no la encuentra
    """
    return db.session.query(Reseña).filter(Reseña.id == reseña_id).first()


def get_all_reseñas_aprobadas():
    """
    Obtener solo las reseñas aprobadas (no borradas).
    """
    return db.session.query(Reseña).filter(Reseña.aprobada == True).all()


def get_all_reseñas():
    """
    Obtener todas las reseñas.
    """
    return db.session.query(Reseña).all()


def get_reseñas_by_user(usuario_id: int):
    """
    Obtener reseñas por id de usuario.
    Devuelve lista vacía si no encuentra ninguna
    """
    return db.session.query(Reseña).filter(Reseña.id_persona == usuario_id).all()


def get_reseña_by_user_and_site(usuario_id: int, sitio_id: int):
    """
    Verifica si un usuario ya tiene una reseña para un sitio específico.
    Devuelve la reseña si existe, None si no existe.
    """
    return (
        db.session.query(Reseña)
        .filter(Reseña.id_persona == usuario_id, Reseña.id_sitio == sitio_id)
        .first()
    )


def get_reseñas_by_site(
    sitio_id: int, page: int = None, per_page: int = None, solo_aprobadas: bool = False
):
    """
    Obtener reseñas por id de sitio.

    Si `page` y `per_page` están provistos, devuelve una tupla (items, total)
    aplicando LIMIT/OFFSET en la base de datos. Si no, devuelve la lista
    completa (compatibilidad hacia atrás).
    # Importar SitioHistorico solo si es necesario dentro de la función
    # from src.core.sitios_historicos.models import SitioHistorico

    Args:
        sitio_id: ID del sitio histórico
        page: Número de página (opcional)
        per_page: Cantidad de items por página (opcional)
        solo_aprobadas: Si es True, filtra solo reseñas aprobadas (para usuarios no autenticados)
    """
    q = db.session.query(Reseña).filter(Reseña.id_sitio == sitio_id)

    # Filtrar solo aprobadas si se solicita (usuarios no autenticados)
    if solo_aprobadas:
        q = q.filter(Reseña.aprobada == True)

    q = q.order_by(Reseña.created_at.desc())

    if page is not None and per_page is not None:
        try:
            page_int = int(page)
            per_page_int = int(per_page)
        except Exception:
            # Si no son enteros válidos, caer en comportamiento por defecto
            return q.all()
        if page_int < 1:
            page_int = 1
        total = q.count()
        items = q.offset((page_int - 1) * per_page_int).limit(per_page_int).all()
        return items, total
    # Compatibilidad: devolver lista completa
    return q.all()


def create_reseña(data):
    """
    Crea una nueva reseña en la base de datos relacional.
    Espera un diccionario con las claves: descripcion, created_at, borrado, id_persona, id_sitio.
    Devuelve (ok, mensaje, reseña_obj)
    """
    try:
        reseña = Reseña(
            descripcion=data["descripcion"],
            created_at=data["created_at"],
            id_persona=data["id_persona"],
            id_sitio=data["id_sitio"],
            aprobada=data.get("aprobada", False),
            puntuacion=data.get("puntuacion", 1),
            estado=data.get("estado", "Pendiente"),
            motivo=data.get("motivo", None),
        )
        db.session.add(reseña)
        db.session.commit()
        db.session.refresh(reseña)
        return True, "Reseña creada correctamente", reseña
    except Exception as e:
        db.session.rollback()
        return False, f"Error al crear reseña: {e}", None


def delete_reseña(reseña_id: int):
    """
    Eliminar reseña por id.
    """
    reseña = get_reseña_by_id(reseña_id)
    if reseña:
        db.session.delete(reseña)
        db.session.commit()
        return True, "Reseña eliminada correctamente"
    else:
        return False, "Reseña no encontrada"


def aprobar_reseña(id_resena):
    """
    Aprueba una reseña específica.
    """
    reseña = get_reseña_by_id(id_resena)
    if reseña:
        reseña.aprobada = True
        reseña.estado = EstadoResenia.APROBADA.value
        db.session.commit()
        return True, "Reseña aprobada correctamente"
    else:
        return False, "Reseña no encontrada"


def rechazar_reseña(id_resena, motivo):
    """
    Rechaza una reseña específica.
    """
    reseña = get_reseña_by_id(id_resena)
    if reseña:
        reseña.aprobada = False
        reseña.estado = EstadoResenia.RECHAZADA.value
        reseña.motivo = motivo
        db.session.commit()
        return True, "Reseña rechazada correctamente"
    else:
        return False, "Reseña no encontrada"


def eliminar_reseña(id_resena):
    """
    Elimina una reseña específica.
    """
    reseña = get_reseña_by_id(id_resena)
    if reseña:
        db.session.delete(reseña)
        db.session.commit()
        return True, "Reseña eliminada correctamente"
    else:
        return False, "Reseña no encontrada"


# busqueda para el listado


def search_reseñas(
    usuario: Optional[str] = None,
    sitio: Optional[str] = None,
    calificacion: Optional[Union[int, str]] = None,
    estado: Optional[str] = None,
    fecha_desde: Optional[Union[datetime, str]] = None,
    fecha_hasta: Optional[Union[datetime, str]] = None,
    ordenar_por_fecha: Optional[str] = None,
    ordenar_por_calificacion: Optional[str] = None,
    order_by: str = "created_at",
    order_dir: str = "desc",
    page: int = 1,
    page_size: int = 10,
) -> Tuple[List[Reseña], int]:
    """Buscar reseñas aplicando filtros."""
    query = db.session.query(Reseña)

    # Texto libre (email completo o parcial)
    if usuario:
        from src.core.usuarios.models import Usuario
        txt = usuario.strip()
        query = query.join(Usuario, Usuario.id == Reseña.id_persona).filter(
            Usuario.email.ilike(f"%{txt}%")
        )

    # Sitio: puede venir como id (numérico) o como nombre (string)
    if sitio:
        s = sitio.strip()
        if s.isdigit():
            query = query.filter(Reseña.id_sitio == int(s))
        else:
            # join con SitioHistorico y filtrar por nombre
            query = query.join(
                SitioHistorico, SitioHistorico.id == Reseña.id_sitio
            ).filter(SitioHistorico.nombre.ilike(f"%{s}%"))

    # Calificación (asegurar tipo int si viene como string)
    if calificacion not in (None, ""):
        try:
            c = int(calificacion)
            query = query.filter(Reseña.puntuacion == c)
        except (ValueError, TypeError):
            pass  # ignorar valor no numérico

    # Estado
    if estado:
        query = query.filter(Reseña.estado == estado)

    # Fechas: aceptar datetime o string 'YYYY-MM-DD'
    def _parse_date(v):
        if not v:
            return None
        if isinstance(v, datetime):
            return v
        try:
            return datetime.fromisoformat(v)
        except Exception:
            try:
                return datetime.strptime(v, "%Y-%m-%d")
            except Exception:
                return None

    desde = _parse_date(fecha_desde)
    hasta = _parse_date(fecha_hasta)
    if desde:
        query = query.filter(Reseña.created_at >= desde)
    if hasta:
        query = query.filter(Reseña.created_at <= hasta)
    
    order_clauses = []
    
    if ordenar_por_fecha:
        if ordenar_por_fecha == "fecha_asc":
            order_clauses.append(Reseña.created_at.asc())
        elif ordenar_por_fecha == "fecha_desc":
            order_clauses.append(Reseña.created_at.desc())
    
    if ordenar_por_calificacion:
        if ordenar_por_calificacion == "calificacion_asc":
            order_clauses.append(Reseña.puntuacion.asc())
        elif ordenar_por_calificacion == "calificacion_desc":
            order_clauses.append(Reseña.puntuacion.desc())
    
    # Si no hay ordenamiento especificado, usar fecha descendente por defecto
    if not order_clauses:
        order_clauses.append(Reseña.created_at.desc())
    
    query = query.order_by(*order_clauses)

    # Conteo total antes de paginar
    total = query.count()

    # Paginación
    if page_size:  # Solo aplico limit/offset si page_size > 0
        query = query.limit(page_size).offset((page - 1) * page_size)
    return query.all(), total


def update_reseña(reseña: Reseña):
    """
    Actualiza una reseña específica.
    """
    db.session.commit()
    db.session.refresh(reseña)


def get_rating_promedio_sitio(sitio_id: int) -> Optional[float]:
    """
    Calcula el rating promedio de un sitio basado en sus reseñas aprobadas y no borradas.
    
    Args:
        sitio_id: ID del sitio histórico
        
    Returns:
        float: Promedio de puntuaciones (1-5) o None si no tiene reseñas válidas
    """
    resultado = db.session.query(
        func.avg(Reseña.puntuacion).label('promedio')
    ).filter(
        Reseña.id_sitio == sitio_id,
        Reseña.aprobada == True,
        Reseña.borrado == False
    ).scalar()
    
    return float(resultado) if resultado is not None else None


def get_ratings_multiples_sitios(sitios_ids: List[int]) -> dict:
    """
    Calcula los ratings promedio para múltiples sitios de forma eficiente.
    
    Args:
        sitios_ids: Lista de IDs de sitios
        
    Returns:
        dict: {sitio_id: rating_promedio} donde rating_promedio puede ser None
    """
    if not sitios_ids:
        return {}
    
    resultados = db.session.query(
        Reseña.id_sitio,
        func.avg(Reseña.puntuacion).label('promedio')
    ).filter(
        Reseña.id_sitio.in_(sitios_ids),
        Reseña.aprobada == True,
        Reseña.borrado == False
    ).group_by(Reseña.id_sitio).all()
    
    # Crear diccionario con todos los sitios, incluso los que no tienen rating
    ratings = {sitio_id: None for sitio_id in sitios_ids}
    
    for sitio_id, promedio in resultados:
        ratings[sitio_id] = float(promedio) if promedio is not None else None
    
    return ratings
