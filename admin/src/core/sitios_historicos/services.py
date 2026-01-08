import csv
from datetime import datetime
from io import StringIO
from os import fstat
from typing import Tuple, Optional, List
from ulid import ULID
from geoalchemy2 import WKTElement
from src.core.sitios_historicos.models import SitioHistorico
from src.core.historial_sitio import crear_historial_sitio
from src.web.helpers.auth_helper import get_user_id

from src.core.sitios_historicos import repository
from geoalchemy2 import WKTElement
from typing import Tuple, Optional, List
from src.core import tags as tags
from src.core import sitio_se_compone_categoria as sitio_cat
from src.core import sitio_compuesto_por_tag as sitio_tag
from src.core import provincias
from src.core import ciudades
from src.core import categorias as categoria
from src.core.tags import services as tags_services
from flask import current_app
from src.core import imagen_sitio as imagen_sitio_core


def _obtener_tags_sitio(sitio: SitioHistorico, solo_nombres: bool = False) -> List:
    """
    Obtiene los tags asociados a un sitio histórico.

    """
    tags = []
    if hasattr(sitio, "sitio_compuesto_por_tag"):
        for sct in sitio.sitio_compuesto_por_tag:
            if hasattr(sct, "tag") and sct.tag:
                tags.append(sct.tag.nombre if solo_nombres else sct.tag)
    return tags


def _procesar_tags_formulario(datos: dict) -> List[str]:
    """
    Procesa los tags seleccionados desde el formulario.

    """
    selected_tags = datos.get("selected_tags", "")
    return [t.strip() for t in selected_tags.split(",") if t.strip()]


def generar_nombre_unico(filename, sitio_id):
    """Genera un nombre único para el archivo usando ULID y organiza por sitio"""
    ext = filename.rsplit(".", 1)[1].lower()
    ulid = str(ULID())
    return f"sitios/{sitio_id}/{ulid}.{ext}"


def guardar_imagen_minio(imagen, sitio_id) -> bool:
    """
    Sube UNA imagen a MinIO y retorna su URL.
    """

    imagen_file = imagen["file"]
    try:
        # Obtener el tamaño del archivo
        imagen_file.seek(0, 2)
        size = imagen_file.tell()
        imagen_file.seek(0)

        print(f"  Tamaño: {size} bytes")

        bucket_name = current_app.config["MINIO_BUCKET"]
        object_name = generar_nombre_unico(imagen_file.filename, sitio_id)

        print(f"  Bucket: {bucket_name}")
        print(f"  Object name: {object_name}")

        client = current_app.storage
        client.put_object(
            bucket_name=bucket_name,
            object_name=object_name,
            data=imagen_file,
            length=size,
            content_type=imagen_file.content_type,
        )

        print("  ✅ Archivo subido a MinIO")
        return imagen_sitio_core.guardar_imagen_sitio(sitio_id, imagen, object_name)

    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def guardar_imagenes(imagenes, sitio_id) -> bool:
    """
    Sube múltiples imágenes a MinIO.
    """
    urls = []
    ok = True
    for imagen in imagenes:
        if imagen and imagen["file"].filename != "":
            ok = guardar_imagen_minio(imagen, sitio_id)

    return ok


def create_sitio_service(data: dict) -> Tuple[bool, str, Optional[SitioHistorico]]:
    """
    Crea un nuevo sitio histórico a partir de los datos proporcionados.
    """
    print("\n🔷 create_sitio_service() llamado")

    location = None
    if data.get("lat") and data.get("lng"):
        location = WKTElement(f"POINT({data['lng']} {data['lat']})", srid=4326)

    sitio = SitioHistorico(
        nombre=data["nombre"],
        descripcion_breve=data["descripcion_breve"],
        descripcion_completa=data["descripcion_completa"],
        ciudad=data.get("ciudad", ""),
        provincia=data["provincia"],
        location=location,
        estado_conservacion=data["estado_conservacion"],
        anio_inauguracion=int(data["anio_inauguracion"]),
        fecha_registro=data.get("fecha_registro"),
        visible=bool(data.get("visible")),
    )

    ok, msg = imagen_sitio_core.validar_imagenes(data["imagenes"])
    if not ok:
        return False, msg, None

    ok, msg, sitio_obj = repository.create_sitio(sitio)

    print(f"  Sitio creado: {ok}")
    print(f"  Sitio ID: {sitio_obj.id if sitio_obj else 'None'}")

    if not ok or not sitio_obj:
        return ok, msg, sitio_obj

    # Guardar imágenes y actualizar el sitio con la URL de la imagen principal
    if "imagenes" in data and data["imagenes"]:
        print(f"  Imágenes a subir: {len(data['imagenes'])}")
        sitio_obj = get_sitio_by_name(data["nombre"])
        sitio.id = sitio_obj.id
        ok = guardar_imagenes(data["imagenes"], sitio.id)

    # Asociar categoría
    if "categoria" in data:
        sitio_cat.create_sitio_categoria(sitio_obj.id, data["categoria"])

    # Asociar tags
    if "tags" in data:
        for tag_nombre in data["tags"]:
            sitio_tag.create(sitio_obj.id, tag_nombre)

    # Crear historial
    if ok and sitio_obj:
        crear_historial_sitio(sitio_obj.id, get_user_id(), "CREACION")

    return ok, msg, sitio_obj


def get_sitio_by_name(nombre: str) -> SitioHistorico:
    return repository.get_sitio_by_name(nombre)


def get_sitio_service(sitio_id: int) -> Optional[SitioHistorico]:
    return repository.get_sitio(sitio_id)


def update_sitio_service(sitio: SitioHistorico, data: dict) -> Tuple[bool, str]:
    if data.get("lat") and data.get("lng"):
        sitio.location = WKTElement(f"POINT({data['lng']} {data['lat']})", srid=4326)
    sitio.nombre = data["nombre"]
    sitio.descripcion_breve = data["descripcion_breve"]
    sitio.descripcion_completa = data["descripcion_completa"]
    sitio.ciudad = data.get("ciudad", "")
    sitio.provincia = data["provincia"]
    estado_viejo = sitio.estado_conservacion
    sitio.estado_conservacion = data["estado_conservacion"]
    sitio.anio_inauguracion = int(data["anio_inauguracion"])
    sitio.visible = bool(data.get("visible"))
    # Actualizar categoría asociada (solo una por ahora)
    if "categoria" in data:
        existentes = sitio_cat.get_categorias_by_sitio(sitio.id)
        for cat in existentes:
            sitio_cat.delete_sitio_categoria(sitio.id, cat.categoria_nombre)
        sitio_cat.create_sitio_categoria(sitio.id, data["categoria"])
    # Actualizar tags asociados
    cambio_tags = False
    if "tags" in data:
        # Eliminar todos los tags actuales
        actuales = sitio_tag.fetch_tags_by_sitio(sitio.id)
        for tag_rel in actuales:
            if str(tag_rel.tag_id) not in data["tags"]:
                cambio_tags = True
            sitio_tag.delete_tag(sitio.id, tag_rel.tag_id)
        # Verificar si hubo cambios en los tags, una sola vez (no hace falta ponerlo en el for)
        if len(actuales) != len(data["tags"]):
            cambio_tags = True
        # Crear nuevas relaciones
        for tag_nombre in data["tags"]:
            sitio_tag.create(sitio.id, tag_nombre)
    ok, mensaje = repository.update_sitio(sitio)
    print(ok, estado_viejo, sitio.estado_conservacion, cambio_tags)
    if ok:
        if estado_viejo != sitio.estado_conservacion:
            print(crear_historial_sitio(sitio.id, get_user_id(), "CAMBIO_DE_ESTADO"))
        if cambio_tags:
            print("Actuales: ", actuales, "  Nuevos:", data["tags"])
            crear_historial_sitio(sitio.id, get_user_id(), "CAMBIO_DE_TAGS")
        crear_historial_sitio(sitio.id, get_user_id(), "EDICION")
    return ok, mensaje


def delete_sitio_service(sitio: SitioHistorico) -> bool:
    if repository.delete_sitio(sitio):
        crear_historial_sitio(sitio.id, get_user_id(), "ELIMINACION")
        return True
    return False


def search_sitios_service(
    texto=None,
    ciudad=None,
    provincia=None,
    categorias=None,
    estado_conservacion=None,
    fecha_desde=None,
    fecha_hasta=None,
    visible=None,
    order_by="fecha_registro",
    order_dir="desc",
    page=1,
    page_size=25,
    tag=None,
    lat=None,
    long=None,
    radius_km=None,
):
    fecha_registro = (fecha_desde, fecha_hasta)

    sitios, total = repository.search_sitios(
        texto=texto,
        ciudad=ciudad,
        provincia=provincia,
        categorias=categorias,
        estado_conservacion=estado_conservacion,
        fecha_registro=fecha_registro,
        visible=visible,
        order_by=order_by,
        order_dir=order_dir,
        page=page,
        page_size=page_size,
        tag=tag,
        lat=lat,
        long=long,
        radius_km=radius_km,
    )
    
    # Añadir ratings a los sitios
    if sitios:
        from src.core import reseñas
        sitios_ids = [sitio.id for sitio in sitios]
        ratings = reseñas.services.get_ratings_multiples_sitios(sitios_ids)
        
        for sitio in sitios:
            sitio.rating_promedio = ratings.get(sitio.id)
    
    return sitios, total


def search_sitios_any_service(
    texto=None,
    ciudad=None,
    tags=None,
    estado_conservacion=None,
    order_by="fecha_registro",
    order_dir="desc",
    page=1,
    page_size=25,
):
    """Wrapper para buscar usando OR (nombre/descripcion OR ciudad OR categoria OR tag).
    Mantiene la misma firma que search_sitios_service pero llama a repository.search_sitios_api
    para no romper comportamientos existentes.
    """
    sitios, total = repository.search_sitios_api(
        texto=texto,
        ciudad=ciudad,
        tags=tags,
        estado_conservacion=estado_conservacion,
        order_by=order_by,
        order_dir=order_dir,
        page=page,
        page_size=page_size,
    )
    
    # Añadir ratings a los sitios
    if sitios:
        from src.core import reseñas
        sitios_ids = [sitio.id for sitio in sitios]
        ratings = reseñas.services.get_ratings_multiples_sitios(sitios_ids)
        
        for sitio in sitios:
            sitio.rating_promedio = ratings.get(sitio.id)
    
    return sitios, total


def search_sitios_advance_service(
    texto=None,
    ciudad=None,
    provincia=None,
    tags=None,
    estado_conservacion=None,
    lat=None,
    lng=None,
    radius_km=None,
    order_by="fecha_registro",
    order_dir="desc",
    page=1,
    page_size=25,
):
    """
    Servicio de búsqueda avanzada de sitios históricos con múltiples filtros.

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
    return repository.search_sitios_api_advance(
        texto=texto,
        ciudad=ciudad,
        provincia=provincia,
        tags=tags,
        estado_conservacion=estado_conservacion,
        lat=lat,
        lng=lng,
        radius_km=radius_km,
        order_by=order_by,
        order_dir=order_dir,
        page=page,
        page_size=page_size,
    )


def exportar_csv_service(filtros: dict) -> Tuple[bool, str, Optional[str]]:
    """
    Exporta sitios históricos a formato CSV aplicando los filtros especificados.

    """
    # Limpiar categorías vacías
    filtros["categorias"] = [
        cat for cat in filtros.get("categorias", []) if cat.strip()
    ]

    try:
        sitios, total = search_sitios_service(
            texto=filtros.get("texto"),
            ciudad=filtros.get("ciudad"),
            provincia=filtros.get("provincia"),
            categorias=filtros.get("categorias"),
            estado_conservacion=filtros.get("estado"),
            fecha_desde=filtros.get("fecha_desde"),
            fecha_hasta=filtros.get("fecha_hasta"),
            visible=filtros.get("visible"),
            order_by=filtros.get("order_by", "fecha_registro"),
            order_dir=filtros.get("order_dir", "desc"),
            page=1,
            page_size=10000,
        )
    except Exception as e:
        return False, f"Error al obtener los datos para exportar: {str(e)}", None

    if not sitios:
        return False, "No hay datos para exportar con los filtros aplicados.", None

    # Generar CSV
    si = StringIO()
    writer = csv.writer(si)
    writer.writerow(
        [
            "ID",
            "Nombre",
            "Descripción breve",
            "Ciudad",
            "Provincia",
            "Estado de conservación",
            "Fecha de registro",
            "Latitud",
            "Longitud",
            "Tags",
        ]
    )

    for sitio in sitios:
        lat = sitio.lat if hasattr(sitio, "lat") else ""
        lon = sitio.lon if hasattr(sitio, "lon") else ""

        # Obtener tags
        tags = _obtener_tags_sitio(sitio, solo_nombres=True)
        tags_str = ", ".join(tags) if tags else ""

        writer.writerow(
            [
                sitio.id,
                sitio.nombre,
                sitio.descripcion_breve,
                sitio.ciudad.nombre if sitio.ciudad else "",
                sitio.provincia,
                sitio.estado_conservacion,
                sitio.fecha_registro.strftime("%Y-%m-%d %H:%M"),
                lat,
                lon,
                tags_str,
            ]
        )

    output = si.getvalue()
    si.close()

    return True, "CSV generado correctamente.", output


def validar_campos_obligatorios_service(datos: dict) -> Tuple[bool, str]:
    """Valida campos obligatorios del formulario"""
    campos_obligatorios = [
        "nombre",
        "descripcion_breve",
        "descripcion_completa",
        "ciudad",
        "provincia",
        "lat",
        "lng",
        "estado_conservacion",
        "anio_inauguracion",
        "categoria",
    ]
    for campo in campos_obligatorios:
        if not datos.get(campo) or str(datos.get(campo)).strip() == "":
            return False, f"El campo {campo} es obligatorio."
    return True, ""


def procesar_provincia_ciudad_service(datos: dict) -> Tuple[str, object]:
    """Procesa y crea provincia/ciudad si no existen"""
    provincia_nombre = datos["provincia"]
    if provincia_nombre.lower().startswith("provincia de "):
        provincia_nombre = provincia_nombre[13:].strip()

    provincia_obj = provincias.get_provincia_by_nombre(provincia_nombre)
    if not provincia_obj:
        _, _, provincia_obj = provincias.create_provincia(provincia_nombre)

    ciudad_obj = ciudades.get_city_by_nombre(datos["ciudad"], provincia_nombre)
    if not ciudad_obj:
        _, _, ciudad_obj = ciudades.create_city(
            {"nombre": datos["ciudad"], "nombre_provincia": provincia_nombre}
        )

    return provincia_nombre, ciudad_obj


def procesar_categoria_service(categoria_nombre: str) -> object:
    """Procesa y crea categoría si no existe"""
    categoria_obj = categoria.get_categoria_by_nombre(categoria_nombre)
    if not categoria_obj:
        _, _, categoria_obj = categoria.create(categoria_nombre)
    return categoria_obj


def preparar_data_sitio_service(
    datos: dict, ciudad_obj, provincia_nombre: str, categoria_obj
) -> dict:
    """Prepara el diccionario de datos para crear/editar sitio"""
    tags_list = _procesar_tags_formulario(datos)

    return {
        "nombre": datos["nombre"],
        "descripcion_breve": datos["descripcion_breve"],
        "descripcion_completa": datos["descripcion_completa"],
        "ciudad": ciudad_obj,
        "provincia": provincia_nombre,
        "lat": datos["lat"],
        "lng": datos["lng"],
        "estado_conservacion": datos["estado_conservacion"],
        "anio_inauguracion": datos["anio_inauguracion"],
        "fecha_registro": datetime.now(),
        "visible": bool(datos.get("visible")),
        "categoria": categoria_obj.nombre,
        "tags": tags_list,
        "imagenes": datos.get("imagenes", []),  # ✅ Agregar las imágenes
    }


def crear_sitio_completo_service(
    datos_form: dict,
) -> Tuple[bool, str, Optional[SitioHistorico]]:
    """
    Servicio completo para crear un sitio histórico.
    Maneja validación, procesamiento de datos y creación.

    """
    # Validar campos obligatorios
    es_valido, mensaje_error = validar_campos_obligatorios_service(datos_form)
    if not es_valido:
        return False, mensaje_error, None

    # Procesar provincia y ciudad
    provincia_nombre, ciudad_obj = procesar_provincia_ciudad_service(datos_form)

    # Procesar categoría
    categoria_obj = procesar_categoria_service(datos_form["categoria"])

    # Preparar datos para crear sitio
    data = preparar_data_sitio_service(
        datos_form, ciudad_obj, provincia_nombre, categoria_obj
    )

    # Crear el sitio
    return create_sitio_service(data)


def editar_sitio_completo_service(
    sitio: SitioHistorico, datos_form: dict
) -> Tuple[bool, str]:
    """
    Servicio completo para editar un sitio histórico.
    Maneja validación, procesamiento de datos y actualización.

    """
    # Validar campos obligatorios
    es_valido, mensaje_error = validar_campos_obligatorios_service(datos_form)
    if not es_valido:
        return False, mensaje_error

    # Procesar provincia y ciudad
    provincia_nombre, ciudad_obj = procesar_provincia_ciudad_service(datos_form)

    # Procesar categoría
    categoria_obj = procesar_categoria_service(datos_form["categoria"])

    # Preparar datos para actualizar sitio
    tags_list = _procesar_tags_formulario(datos_form)

    data = {
        "nombre": datos_form["nombre"],
        "descripcion_breve": datos_form["descripcion_breve"],
        "descripcion_completa": datos_form["descripcion_completa"],
        "ciudad": ciudad_obj,
        "provincia": provincia_nombre,
        "lat": datos_form["lat"],
        "lng": datos_form["lng"],
        "estado_conservacion": datos_form["estado_conservacion"],
        "anio_inauguracion": datos_form["anio_inauguracion"],
        "visible": bool(datos_form.get("visible")),
        "categoria": categoria_obj.nombre,
        "tags": tags_list,
    }

    # Actualizar el sitio
    return update_sitio_service(sitio, data)


def eliminar_sitio_completo_service(
    sitio_id: int, confirmado: bool
) -> Tuple[bool, str, Optional[str]]:
    """
    Servicio completo para eliminar un sitio histórico con confirmación.

    """
    # Obtener el sitio
    sitio = get_sitio_service(sitio_id)
    if not sitio:
        return False, "Sitio no encontrado.", None

    # Si no está confirmado, devolver parámetro para confirmación
    if not confirmado:
        return True, "Requiere confirmación.", f"confirm_delete={sitio_id}"

    # Eliminar el sitio
    ok = delete_sitio_service(sitio)
    if ok:
        return True, "Sitio eliminado.", None
    else:
        return False, "Error al eliminar el sitio.", None


def obtener_sitio_para_detalle_service(
    sitio_id: int,
) -> Tuple[bool, str, Optional[SitioHistorico], Optional[List]]:
    """
    Obtiene un sitio histórico con todos sus datos preparados para mostrar detalle.

    """
    sitio = get_sitio_service(sitio_id)
    if not sitio:
        return False, "Sitio no encontrado.", None, None

    # Obtener tags asociados
    tags = _obtener_tags_sitio(sitio, solo_nombres=False)

    return True, "Sitio encontrado.", sitio, tags


def obtener_sitio_para_edicion_service(
    sitio_id: int,
) -> Tuple[
    bool, str, Optional[SitioHistorico], Optional[List], Optional[List], Optional[List]
]:
    """
    Obtiene un sitio histórico con todos sus datos preparados para edición.

    """
    sitio = get_sitio_service(sitio_id)
    if not sitio:
        return False, "Sitio no encontrado.", None, None, None, None

    # Obtener datos para el formulario
    categorias = categoria.get_all_categories()
    tags_disponibles = tags_services.search_tags()

    # Obtener tags del sitio
    sitio_tags = _obtener_tags_sitio(sitio, solo_nombres=False)

    return True, "Sitio encontrado.", sitio, categorias, tags_disponibles, sitio_tags


def listar_sitios_completo_service(
    filtros: dict, page: int, page_size: int = 25
) -> dict:
    """
    Servicio completo para obtener el listado de sitios con todos los datos necesarios.

    """
    # Obtener sitios con filtros
    sitios, total = search_sitios_service(
        texto=filtros.get("texto"),
        ciudad=filtros.get("ciudad"),
        provincia=filtros.get("provincia"),
        categorias=filtros.get("categorias"),
        estado_conservacion=filtros.get("estado"),
        fecha_desde=filtros.get("fecha_desde"),
        fecha_hasta=filtros.get("fecha_hasta"),
        visible=filtros.get("visible"),
        order_by=filtros.get("order_by", "fecha_registro"),
        order_dir=filtros.get("order_dir", "desc"),
        page=page,
        page_size=page_size,
        tag=filtros.get("tag"),
    )

    # Calcular páginas
    total_pages = (total + page_size - 1) // page_size

    # Obtener datos para filtros
    provincias_data = provincias.get_all_provincias()
    categorias_data = categoria.get_all_categories()
    ciudades_data = ciudades.get_all_cities()
    tags_data = tags.get_all_tags_ordered_name()

    return {
        "sitios": sitios,
        "page": page,
        "total_pages": total_pages,
        "total": total,  # Total real de registros, no solo los de la página
        "provincias": provincias_data,
        "categorias": categorias_data,
        "ciudades": ciudades_data,
        "tags": tags_data,
    }


def procesar_filtros_request_service(request_args) -> dict:
    """
    Procesa los parámetros de filtros desde request.args y los normaliza.

    """
    texto = request_args.get("texto", "").strip()
    ciudad = request_args.get("ciudades", "").strip()
    provincia = request_args.get("provincia", "").strip()
    categorias = request_args.getlist("categorias")
    estado = request_args.get("estado")
    fecha_desde = request_args.get("fecha_desde")
    fecha_hasta = request_args.get("fecha_hasta")
    order_by = request_args.get("order_by", "fecha_registro")
    order_dir = request_args.get("order_dir", "desc")
    visible_param = request_args.get("visible", "all")
    tag = request_args.get("tags", "").strip()

    # Procesar visible
    visible = None
    if visible_param == "true":
        visible = True
    elif visible_param == "false":
        visible = False

    return {
        "texto": texto,
        "ciudad": ciudad,
        "provincia": provincia,
        "categorias": categorias,
        "estado": estado,
        "fecha_desde": fecha_desde,
        "fecha_hasta": fecha_hasta,
        "visible": visible,
        "order_by": order_by,
        "order_dir": order_dir,
        "tag": tag,
    }
