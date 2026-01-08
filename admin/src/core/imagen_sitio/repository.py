from typing import List, Optional
from src.core.database import db
from src.core.imagen_sitio.models import ImagenSitio


def guardar_imagen_sitio(
    sitio_id: int,
    url: str,
    titulo: str,
    descripcion: str,
    es_portada: bool,
    orden: int = 0,
) -> bool:
    """
    Guarda una imagen de sitio en la base de datos.
    Si la imagen se marca como portada, desmarca la portada anterior.

    Args:
        sitio_id: ID del sitio histórico
        url: URL de la imagen en MinIO
        titulo: Título de la imagen
        descripcion: Descripción de la imagen
        es_portada: Si la imagen es portada del sitio
        orden: Orden de visualización de la imagen

    Returns:
        bool: True si se guardó correctamente
    """
    try:
        # Si la nueva imagen es portada, desmarcar la portada actual
        if es_portada:
            portada_actual = (
                db.session.query(ImagenSitio)
                .filter_by(sitio_id=sitio_id, es_portada=True)
                .first()
            )

            if portada_actual:
                portada_actual.es_portada = False
                print(f"✅ Portada anterior (ID: {portada_actual.id}) desmarcada")

        # Crear y guardar la nueva imagen
        nueva_imagen = ImagenSitio(
            sitio_id=sitio_id,
            url=url,
            titulo=titulo,
            descripcion=descripcion,
            es_portada=es_portada,
            orden=orden,
        )
        db.session.add(nueva_imagen)
        db.session.commit()

        if es_portada:
            print(f"✅ Nueva portada establecida (ID: {nueva_imagen.id})")

        return True
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al guardar imagen de sitio: {e}")
        return False


def get_imagenes_by_sitio(sitio_id: int) -> List[ImagenSitio]:
    """
    Obtiene todas las imágenes de un sitio ordenadas por el campo orden.

    Args:
        sitio_id: ID del sitio histórico

    Returns:
        List[ImagenSitio]: Lista de imágenes del sitio ordenadas
    """
    return (
        db.session.query(ImagenSitio)
        .filter_by(sitio_id=sitio_id)
        .order_by(ImagenSitio.orden, ImagenSitio.id)
        .all()
    )


def get_imagen_by_id(imagen_id: int) -> Optional[ImagenSitio]:
    """
    Obtiene una imagen por su ID.

    Args:
        imagen_id: ID de la imagen

    Returns:
        ImagenSitio: Objeto ImagenSitio o None
    """
    return db.session.query(ImagenSitio).get(imagen_id)


def delete_imagen_sitio(imagen_id: int) -> bool:
    """
    Elimina una imagen de la base de datos.

    Args:
        imagen_id: ID de la imagen

    Returns:
        bool: True si se eliminó correctamente
    """
    try:
        imagen = get_imagen_by_id(imagen_id)
        if imagen:
            db.session.delete(imagen)
            db.session.commit()
            return True, "Imagen eliminada correctamente."
        return False, "Imagen no encontrada."
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al eliminar imagen: {e}")
        return False, "Error al eliminar imagen."


def update_imagen_sitio(imagen: ImagenSitio) -> bool:
    """
    Actualiza una imagen en la base de datos.

    Args:
        imagen: Objeto ImagenSitio con los datos actualizados

    Returns:
        bool: True si se actualizó correctamente
    """
    try:
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al actualizar imagen: {e}")
        return False


def desmarcar_portada(sitio_id: int) -> None:
    """
    Desmarca la imagen que actualmente es portada para un sitio dado.

    Args:
        sitio_id: ID del sitio histórico
    """
    try:
        portada_actual = (
            db.session.query(ImagenSitio)
            .filter_by(sitio_id=sitio_id, es_portada=True)
            .first()
        )

        if portada_actual:
            portada_actual.es_portada = False
            db.session.commit()
            print(f"✅ Portada anterior (ID: {portada_actual.id}) desmarcada")
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al cambiar portada: {e}")


def cambiar_portada_sitio(sitio_id: int, nueva_portada_id: int) -> bool:
    """
    Cambia la portada de un sitio a una imagen específica.
    Desmarca la portada actual y marca la nueva.

    Args:
        sitio_id: ID del sitio histórico
        nueva_portada_id: ID de la imagen que será la nueva portada

    Returns:
        bool: True si se cambió correctamente
    """
    try:
        # Desmarcar portada actualk
        portada_actual = (
            db.session.query(ImagenSitio)
            .filter_by(sitio_id=sitio_id, es_portada=True)
            .first()
            or None
        )

        if portada_actual:
            portada_actual.es_portada = False

        # Marcar la nueva portada
        nueva_portada = (
            db.session.query(ImagenSitio)
            .filter_by(id=nueva_portada_id, sitio_id=sitio_id)
            .first()
        )

        if nueva_portada:
            nueva_portada.es_portada = True
            db.session.commit()
            print(f"✅ Portada cambiada a imagen ID: {nueva_portada_id}")
            return True
        else:
            db.session.rollback()
            print(
                f"❌ No se encontró la imagen ID: {nueva_portada_id} para el sitio ID: {sitio_id}"
            )
            return False

    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al cambiar portada: {e}")
        return False


def tiene_portada(sitio_id: int) -> bool:
    """
    Verifica si un sitio tiene una imagen marcada como portada.

    Args:
        sitio_id: ID del sitio histórico

    Returns:
        bool: True si existe una portada, False en caso contrario
    """
    portada = (
        db.session.query(ImagenSitio)
        .filter_by(sitio_id=sitio_id, es_portada=True)
        .first()
    )

    return portada is not None


def actualizar_orden_imagenes(ordenes: dict) -> tuple[bool, str]:
    """
    Actualiza el orden de múltiples imágenes.

    Args:
        ordenes: Diccionario con {imagen_id: nuevo_orden}

    Returns:
        tuple: (bool, str) - (éxito, mensaje)
    """
    try:
        for imagen_id, nuevo_orden in ordenes.items():
            imagen = get_imagen_by_id(int(imagen_id))
            if imagen:
                imagen.orden = int(nuevo_orden)

        db.session.commit()
        return True, "Orden actualizado correctamente"
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al actualizar orden: {e}")
        return False, f"Error al actualizar orden: {str(e)}"


def get_imagen_portada_by_sitio(sitio_id: int) -> Optional[ImagenSitio]:
    """
    Obtiene la imagen marcada como portada de un sitio histórico.

    Args:
        sitio_id: ID del sitio histórico

    Returns:
        ImagenSitio: Objeto ImagenSitio o None si no hay portada
    """
    return (
        db.session.query(ImagenSitio)
        .filter_by(sitio_id=sitio_id, es_portada=True)
        .first()
    )