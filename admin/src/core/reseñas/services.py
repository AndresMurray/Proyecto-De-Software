from src.core.reseñas import repository
from typing import Tuple, List, Optional
from datetime import datetime
from src.core.reseñas.models import Reseña
from src.core.EstadoResenia import EstadoResenia
from src.core import sitios_historicos
from src.core import usuarios


def get_all_reseñas():
    """
    Obtener todas las reseñas.
    """
    return repository.get_all_reseñas()


def get_all_reseñas_aprobadas():
    """
    Obtener solo las reseñas aprobadas (no borradas).
    """
    return repository.get_all_reseñas_aprobadas()


def get_reseña_by_id(reseña_id: int):
    """
    Obtener reseña por id.
    Devuelve none si no la encuentra
    """
    return repository.get_reseña_by_id(reseña_id)


def get_reseñas_by_user(usuario_id: int):
    """
    Obtener reseñas por id de usuario.
    Devuelve lista vacía si no encuentra ninguna
    """
    return repository.get_reseñas_by_user(usuario_id)


def get_reseña_by_user_and_site(usuario_id: int, sitio_id: int):
    """
    Verifica si un usuario ya tiene una reseña para un sitio específico.
    Devuelve la reseña si existe, None si no existe.
    """
    return repository.get_reseña_by_user_and_site(usuario_id, sitio_id)


def get_reseñas_by_site(
    sitio_id: int, page: int = None, per_page: int = None, solo_aprobadas: bool = False
):
    """
    Obtener reseñas por id de sitio.

    Si se pasan `page` y `per_page`, delega al repository la paginación y
    devuelve una tupla (items, total). Si no se pasan, mantiene el
    comportamiento previo y devuelve una lista completa.

    Args:
        sitio_id: ID del sitio histórico
        page: Número de página (opcional)
        per_page: Cantidad de items por página (opcional)
        solo_aprobadas: Si es True, filtra solo reseñas aprobadas (para usuarios no autenticados)
    """
    return repository.get_reseñas_by_site(
        sitio_id, page=page, per_page=per_page, solo_aprobadas=solo_aprobadas
    )


def create_reseña(data: dict):
    """
    Valida los datos mínimos para crear una reseña y delega en repository.create_reseña.

    Espera un diccionario con claves: descripcion, id_persona, id_sitio.
    Opcionales: created_at (datetime o ISO string), aprobada (bool), puntuacion (int), motivo (str), estado (str).

    Devuelve la tupla que retorna el repository: (ok: bool, mensaje: str, reseña_obj | None)
    """
    errors = []

    # descripcion
    descripcion = data.get("descripcion")
    if not descripcion or not isinstance(descripcion, str) or not descripcion.strip():
        errors.append("descripcion es requerida")
    else:
        descripcion = descripcion.strip()
        if len(descripcion) > 255:
            errors.append("descripcion no puede exceder 255 caracteres")

    # created_at (aceptar datetime o ISO string)
    created_at = data.get("created_at")
    if created_at:
        if isinstance(created_at, str):
            try:
                created_at = datetime.fromisoformat(created_at)
            except Exception:
                errors.append("created_at debe ser una fecha ISO o datetime")
        elif not isinstance(created_at, datetime):
            errors.append("created_at debe ser datetime")
    else:
        created_at = datetime.utcnow()

    # id_persona
    id_persona = data.get("id_persona")
    try:
        id_persona = int(id_persona)
    except Exception:
        errors.append("id_persona debe ser un entero válido")

    # id_sitio
    id_sitio = data.get("id_sitio")
    try:
        id_sitio = int(id_sitio)
    except Exception:
        errors.append("id_sitio debe ser un entero válido")

    # puntuacion
    puntuacion = data.get("puntuacion", data.get("puntuación", 1))
    try:
        puntuacion = int(puntuacion)
        if puntuacion < 1 or puntuacion > 5:
            errors.append("puntuacion debe estar entre 1 y 5")
    except Exception:
        errors.append("puntuacion debe ser un entero")

    # motivo
    motivo = data.get("motivo")
    if motivo is not None:
        if not isinstance(motivo, str):
            errors.append("motivo debe ser texto")
        elif len(motivo) > 255:
            errors.append("motivo no puede exceder 255 caracteres")

    # estado
    estado = data.get("estado", EstadoResenia.PENDIENTE.value)
    valid_estados = [e.value for e in EstadoResenia]
    if estado not in valid_estados:
        errors.append(f"estado no válido, valores permitidos: {valid_estados}")

    # aprobada
    aprobada = bool(data.get("aprobada", False))

    # Validar existencia de usuario y sitio (si se parsearon correctamente los ids)
    if isinstance(id_persona, int):
        user_obj = usuarios.services.get_user(id_persona)
        if not user_obj:
            errors.append("usuario no encontrado")
    if isinstance(id_sitio, int):
        sitio_obj = sitios_historicos.services.get_sitio_service(id_sitio)
        if not sitio_obj:
            errors.append("sitio no encontrado")

    if errors:
        return False, "; ".join(errors), None

    payload = {
        "descripcion": descripcion,
        "created_at": created_at,
        "id_persona": id_persona,
        "id_sitio": id_sitio,
        "aprobada": aprobada,
        "puntuacion": puntuacion,
        "estado": estado,
        "motivo": motivo,
    }

    return repository.create_reseña(payload)


def delete_reseña(reseña_id: int):
    """
    Eliminar reseña por id.
    """
    reseña = get_reseña_by_id(reseña_id)
    if not reseña:
        return False, "Reseña no encontrada."
    repository.delete_reseña(reseña_id)
    return True, "Reseña eliminada correctamente."


def aprobar_reseña(id_resena):
    """
    Aprueba una reseña específica.
    """
    reseña = get_reseña_by_id(id_resena)
    if not reseña:
        return False, "Reseña no encontrada."
    if reseña.estado == "Aprobada":
        return False, "La reseña ya está aprobada."
    if reseña.estado == "Rechazada":
        return False, "No se puede aprobar una reseña rechazada."
    repository.aprobar_reseña(id_resena)
    return True, "Reseña aprobada."


def rechazar_reseña(id_resena, motivo):
    """
    Rechaza una reseña específica.
    """
    reseña = get_reseña_by_id(id_resena)
    if not reseña:
        return False, "Reseña no encontrada."
    if reseña.estado == "Rechazada":
        return False, "La reseña ya está rechazada."
    if reseña.estado == "Aprobada":
        return False, "No se puede rechazar una reseña aprobada."
    if not (5 <= len(motivo) <= 200):
        return False, "El motivo debe tener entre 5 y 200 caracteres."
    repository.rechazar_reseña(id_resena, motivo)
    return True, "Reseña rechazada."


def search_reseñas(
    usuario=None,
    sitio=None,
    calificacion=None,
    estado=None,
    fecha_desde=None,
    fecha_hasta=None,
    ordenar_por_fecha=None,
    ordenar_por_calificacion=None,
    page=1,
    page_size=10,
):

    return repository.search_reseñas(
        usuario=usuario,
        sitio=sitio,
        calificacion=calificacion,
        estado=estado,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        ordenar_por_fecha=ordenar_por_fecha,
        ordenar_por_calificacion=ordenar_por_calificacion,
        page=page,
        page_size=page_size,
    )


def prepararTemplate(filtros: dict, page: int, page_size: int = 10) -> dict:
    """
    Servicio completo para obtener el listado de reseñas con todos los datos necesarios.

    """
    reseñas, total = search_reseñas(
        usuario=filtros.get("usuario"),
        sitio=filtros.get("sitio"),
        calificacion=filtros.get("calificacion"),
        estado=filtros.get("estado"),
        fecha_desde=filtros.get("fecha_desde"),
        fecha_hasta=filtros.get("fecha_hasta"),
        ordenar_por_fecha=filtros.get("ordenar_por_fecha"),
        ordenar_por_calificacion=filtros.get("ordenar_por_calificacion"),
        page=page,
        page_size=page_size,
    )

    # Calcular páginas
    total_pages = (total + page_size - 1) // page_size

    sitios_map = {}
    users_map = {}

    for r in reseñas:
        sid = getattr(r, "id_sitio", None)
        uid = getattr(r, "id_persona", None)

        if sid and sid not in sitios_map:
            sitio_obj = sitios_historicos.services.get_sitio_service(sid)
            if sitio_obj:
                sitios_map[sid] = sitio_obj

        if uid and uid not in users_map:
            user_obj = usuarios.services.get_user(uid)
            if user_obj:
                users_map[uid] = user_obj

    return {
        "page": page,
        "total_pages": total_pages,
        "total": total,  # Total real de registros, no solo los de la página
        "reseñas": reseñas,
        "sitios": list(sitios_map.values()),
        "users": list(users_map.values()),
    }


def procesar_filtros(request_args) -> dict:
    """
    Procesa los parámetros de filtros desde request.args y los normaliza.

    """
    usuario = request_args.get("usuario", "").strip()
    sitio = request_args.get("sitio", "").strip()
    calificacion = request_args.get("calificacion", "").strip()
    estado = request_args.get("estado")
    fecha_desde = request_args.get("fecha_desde")
    fecha_hasta = request_args.get("fecha_hasta")
    ordenar_por_fecha = request_args.get("ordenar_por_fecha", "")
    ordenar_por_calificacion = request_args.get("ordenar_por_calificacion", "")

    return {
        "usuario": usuario,
        "sitio": sitio,
        "calificacion": calificacion,
        "estado": estado,
        "fecha_desde": fecha_desde,
        "fecha_hasta": fecha_hasta,
        "ordenar_por_fecha": ordenar_por_fecha,
        "ordenar_por_calificacion": ordenar_por_calificacion,
    }


def update_reseña(reseña: Reseña):
    """
    Actualiza una reseña específica.
    """
    return repository.update_reseña(reseña)


def get_rating_promedio_sitio(sitio_id: int) -> Optional[float]:
    """
    Calcula el rating promedio de un sitio basado en sus reseñas aprobadas.
    
    Args:
        sitio_id: ID del sitio histórico
        
    Returns:
        float: Promedio de puntuaciones (1-5) o None si no tiene reseñas
    """
    return repository.get_rating_promedio_sitio(sitio_id)


def get_ratings_multiples_sitios(sitios_ids: List[int]) -> dict:
    """
    Calcula los ratings promedio para múltiples sitios de forma eficiente.
    
    Args:
        sitios_ids: Lista de IDs de sitios
        
    Returns:
        dict: {sitio_id: rating_promedio} donde rating_promedio puede ser None
    """
    return repository.get_ratings_multiples_sitios(sitios_ids)
