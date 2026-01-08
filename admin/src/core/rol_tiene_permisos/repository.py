from src.core.rol_tiene_permisos.models import Rol_tiene_permiso
from src.core.database import db


def create(role, permission):
    """
    Asigna un permiso a un rol.
    """

    rol_tiene_permiso = Rol_tiene_permiso(rol_id=role, permiso_id=permission)
    db.session.add(rol_tiene_permiso)
    db.session.commit()
    db.session.refresh(rol_tiene_permiso)
    return rol_tiene_permiso


def fetch_permissions_by_role(role):
    """Busca los permisos asignados a un rol especifico"""
    return (
        db.session.query(Rol_tiene_permiso)
        .filter(Rol_tiene_permiso.rol_id == role.strip())
        .all()
    )
