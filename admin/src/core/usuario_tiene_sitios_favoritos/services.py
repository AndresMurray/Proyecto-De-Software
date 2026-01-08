from src.core.usuario_tiene_sitios_favoritos import repository as repo
from src.core import usuarios


def check_favourite_exists(user_id: int, site_id: int) -> bool:
    """
    Verifica si un sitio ya está en los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio.
    :return: True si el sitio está en favoritos, False en caso contrario.
    """
    return repo.check_favourite_exists(user_id, site_id)


def add_favourite_user(user_id: int, site_id: int):
    """
    Agrega un sitio a los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio a agregar a favoritos.
    :return: None
    """
    exists = check_favourite_exists(user_id, site_id)
    user = usuarios.get_user(user_id)
    if (
        not exists
        and user
        and user.activo
        and not user.eliminado
        and user.rol == "usuario publico"
    ):
        return repo.add_favourite_user(user_id, site_id)
    return "El sitio ya está en los favoritos del usuario."


def get_favourite_sites_user(user_id: int):
    """
    Obtiene los sitios favoritos de un usuario.

    :param user_id: ID del usuario.
    :return: Lista de sitios favoritos del usuario.
    """
    return repo.get_favourite_sites_user(user_id)


def get_paginated_favourites(user_id: int, page: int, per_page: int):
    """
    Obtiene los sitios favoritos de un usuario con paginación.

    :param user_id: ID del usuario.
    :param page: Número de página.
    :param per_page: Cantidad de elementos por página.
    :return: Una tupla con la lista de sitios favoritos y el total de favoritos.
    """
    return repo.get_paginated_favourites(user_id, page, per_page)


def delete_favourite_user(user_id: int, site_id: int):
    """
    Elimina un sitio de los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio a eliminar de favoritos.
    :return: None
    """
    user = usuarios.get_user(user_id)
    if user and user.activo and not user.eliminado and user.rol == "usuario publico":
        return repo.delete_favourite_user(user_id, site_id)
    return None
