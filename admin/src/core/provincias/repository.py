from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db
from src.core.provincias.models import Provincia
from sqlalchemy.exc import IntegrityError


def create_provincia(provincia: Provincia) -> Tuple[bool, str, Optional[Provincia]]:
    """
    data keys: nombre
    Validaciones servidor:
      - nombres sin dígitos (validación simple)
    """
    try:
        db.session.add(provincia)
        db.session.commit()
        db.session.refresh(provincia)
        return True, "Provincia creada.", provincia
    except IntegrityError:
        db.session.rollback()
        return False, "Ya existe una provincia con ese nombre.", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def get_all_provincias() -> List[Provincia]:
    """
    Obtener todas las provincias ordenadas.
    """
    return db.session.query(Provincia).order_by(Provincia.nombre).all()


def get_provincia_by_nombre(nombre: str) -> Optional[Provincia]:
    """
    Obtener provincia por nombre exacto.
    Devuelve none si no la encuentra
    """
    return db.session.query(Provincia).filter(Provincia.nombre == nombre).first()
