from typing import List, Optional
from src.core.imagen_sitio import repository
from src.core.imagen_sitio.models import ImagenSitio
from flask import current_app


def guardar_imagen_sitio(sitio_id: int, imagen, url, orden: int = 0) -> bool:
    """
    Llama al repositorio para guardar la imagen de sitio en la base de datos.

    """
    url_imagen = url
    titulo = imagen["titulo"]
    descripcion = imagen["descripcion"]
    es_portada = imagen["es_portada"]
    if es_portada and repository.tiene_portada(sitio_id):
        repository.desmarcar_portada(sitio_id)

    return repository.guardar_imagen_sitio(
        sitio_id, url_imagen, titulo, descripcion, es_portada, orden
    )


def validar_imagenes(imagenes: List[dict]) -> (bool, str):
    """
    Valida la lista de imágenes con metadata.

    """

    if not imagenes or len(imagenes) == 0:
        return True, "Creando sitio sin imagen."

    if len(imagenes) > 10:
        return False, "No se pueden subir más de 10 imágenes por sitio histórico."

    for imagen in imagenes:
        archivo = imagen["file"]
        extension = archivo.filename.split(".")[-1].lower()
        if extension not in ["jpg", "png", "webp"]:
            return False, "Los formatos de imagen permitidos son: jpg, png, webp."

        archivo.seek(0, 2)
        size = archivo.tell()
        if size > 5 * 1024 * 1024:
            return False, "El tamaño de la imagen excede el límite de 5MB."

    return True, "Todas las imágenes son válidas."


def get_imagenes_by_sitio(sitio_id: int) -> List[ImagenSitio]:
    """
    Obtiene todas las imágenes de un sitio.

    Args:
        sitio_id: ID del sitio histórico

    Returns:
        List[ImagenSitio]: Lista de imágenes del sitio
    """
    return repository.get_imagenes_by_sitio(sitio_id)


def get_imagen_by_id(imagen_id: int) -> Optional[ImagenSitio]:
    """
    Obtiene una imagen por su ID.

    Args:
        imagen_id: ID de la imagen

    Returns:
        ImagenSitio: Objeto ImagenSitio o None
    """
    return repository.get_imagen_by_id(imagen_id)


def delete_imagen_sitio(imagen: ImagenSitio) -> bool:
    """
    Elimina una imagen de la base de datos y de MinIO.

    Args:
        imagen: Objeto ImagenSitio a eliminar

    Returns:
        bool: True si se eliminó correctamente
    """
    if imagen.es_portada:
        return (
            False,
            "No se puede eliminar una imagen que es portada, primero debe cambiar la misma",
        )

    # Primero eliminar de MinIO
    try:

        bucket_name = current_app.config["MINIO_BUCKET"]
        object_name = imagen.url  # La URL contiene el object_name

        client = current_app.storage
        client.remove_object(bucket_name=bucket_name, object_name=object_name)
        print(f"✅ Imagen eliminada de MinIO: {object_name}")
    except Exception as e:
        print(f"⚠️ Error al eliminar imagen de MinIO: {e}")
        # Continuar con la eliminación de la BD aunque falle MinIO

    # Luego eliminar de la base de datos
    return repository.delete_imagen_sitio(imagen.id)


def update_imagen_sitio(imagen: ImagenSitio) -> bool:
    """
    Actualiza una imagen.

    Args:
        imagen: Objeto ImagenSitio con los datos actualizados

    Returns:
        bool: True si se actualizó correctamente
    """
    return repository.update_imagen_sitio(imagen)


def cambiar_portada_sitio(sitio_id: int, nueva_portada_id: int) -> bool:
    return repository.cambiar_portada_sitio(sitio_id, nueva_portada_id)


def actualizar_orden_imagenes(ordenes: dict) -> tuple[bool, str]:
    """
    Actualiza el orden de múltiples imágenes.

    Args:
        ordenes: Diccionario con {imagen_id: nuevo_orden}

    Returns:
        tuple: (bool, str) - (éxito, mensaje)
    """
    return repository.actualizar_orden_imagenes(ordenes)

def get_imagen_portada_by_sitio(sitio_id: int) -> Optional[ImagenSitio]:
    """
    Obtiene la imagen portada de un sitio histórico.

    Args:
        sitio_id: ID del sitio histórico

    Returns:
        ImagenSitio: Objeto ImagenSitio marcado como portada o None
    """
    return repository.get_imagen_portada_by_sitio(sitio_id)
