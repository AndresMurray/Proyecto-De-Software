from src.core.database import db
from src.core.rol_permisos.models import Rol_permiso


def create(name):
    """Crea un permiso dado el nombre recibido por parametro"""
    permiso = Rol_permiso(nombre=name)
    db.session.add(permiso)
    db.session.commit()
    db.session.refresh(permiso)
    return permiso


def fetch_by_name(name):
    """Busca un permiso por su nombre"""
    return (
        db.session.query(Rol_permiso).filter(Rol_permiso.nombre == name.strip()).first()
    )
