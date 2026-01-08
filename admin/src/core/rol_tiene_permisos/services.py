from src.core.rol_permisos import services
from src.core.rol_tiene_permisos import repository


def create(role, permission):
    """
    Asigna un permiso a un rol.
    """
    from src.core import roles

    rol = roles.fetch_by_nombre(role)
    if not rol:
        return "Rol no encontrado"

    permiso = services.fetch_by_nombre(permission)
    if not permiso:
        return "Permiso no encontrado"

    return repository.create(rol.nombre, permiso.nombre)


def fetch_permissions_by_role(role):
    """
    Obtiene todos los permisos asignados a un rol específico.
    """
    from src.core import roles
    from src.core.rol_tiene_permisos.models import Rol_tiene_permiso

    rol = roles.fetch_by_nombre(role)
    if not rol:
        return "Rol no encontrado"

    return repository.fetch_permissions_by_role(rol.nombre)
