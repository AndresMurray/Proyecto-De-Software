from src.core.sitio_se_compone_categoria import repository


def create_sitio_categoria(sitio_id, categoria_nombre):
    """
    Asigna una categoria a un sitio.
    """
    return repository.create_sitio_categoria(sitio_id, categoria_nombre)


def get_categorias_by_sitio(sitio_id):
    """Busca las categorias asignadas a un sitio especifico"""
    return repository.get_categorias_by_sitio(sitio_id)


def delete_sitio_categoria(sitio_id, categoria_nombre):
    """Elimina la relacion de una categoria con un sitio"""
    return repository.delete_sitio_categoria(sitio_id, categoria_nombre)


def get_sitios_by_categoria(categoria_nombre):
    """Busca los sitios asignados a una categoria especifica"""
    return repository.get_sitios_by_categoria(categoria_nombre)
