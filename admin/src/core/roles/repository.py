from src.core.database import db
from src.core.roles.models import Rol


# Encargado de consultas a la base de datos relacionadas con roles
def fetch_by_name(name: str):
    """
    Busca un rol por su nombre.
    """
    return db.session.query(Rol).filter(Rol.nombre == name).first()


def create(name):
    """
    Crea un nuevo rol con el nombre dado.
    """
    rol = Rol(nombre=name)
    db.session.add(rol)
    db.session.commit()
    db.session.refresh(rol)
    return rol
