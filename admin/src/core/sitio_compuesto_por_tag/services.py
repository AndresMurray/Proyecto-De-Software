from src.core.sitio_compuesto_por_tag import repository
from src.core.tags import services as tag_services
from src.core import sitios_historicos


def create(sitio_id, tag_id):
    """
    Asigna un tag a un sitio.
    """
    sitio = sitios_historicos.get_sitio_service(sitio_id)
    if not sitio:
        return "Sitio no encontrado"

    tag = tag_services.get_tag_by_id(tag_id)
    if not tag:
        return "Tag no encontrado"

    return repository.create(sitio_id, tag_id)


def fetch_tags_by_sitio(sitio_id):
    """Busca los tags asignados a un sitio especifico"""
    sitio = sitios_historicos.get_sitio_service(sitio_id)
    if not sitio:
        return "Sitio no encontrado"

    return repository.fetch_tags_by_sitio(sitio_id)


def fetch_sitio_by_tag(tag_id):
    """Busca los sitios asignados a un tag especifico"""
    tag = tag_services.get_tag_by_id(tag_id)
    if not tag:
        return []

    return repository.fetch_sitio_by_tag(tag.id)


def delete_tag(sitio_id, tag_id):
    """Elimina la relacion de un tag con un sitio"""
    sitio = sitios_historicos.get_sitio_service(sitio_id)
    if not sitio:
        return "Sitio no encontrado"

    tag = tag_services.get_tag_by_id(tag_id)
    if not tag:
        return "Tag no encontrado"

    return repository.delete_tag(sitio_id, tag.id)
