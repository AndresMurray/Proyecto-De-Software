from src.core.rol_permisos.models import Rol_permiso
from src.core.rol_permisos import repository


def fetch_by_nombre(name: str):
    """
    Busca un permiso por su nombre.
    """
    if name is None:
        return None
    if name.strip() == "":
        return None
    return repository.fetch_by_name(name)


def create(name):
    """
    Crea un nuevo permiso con el nombre dado.
    """
    if name is None:
        return None
    if name.strip() == "":
        return None
    return repository.create(name)
