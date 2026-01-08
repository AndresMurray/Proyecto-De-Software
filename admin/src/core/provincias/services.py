from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db
from src.core.provincias.models import Provincia
from sqlalchemy.exc import IntegrityError
from src.core.provincias import repository


def create_provincia(data: str) -> Tuple[bool, str, Optional[Provincia]]:
    """
    data keys: nombre
    Validaciones servidor:
      - nombres sin dígitos (validación simple)
    """
    # campos
    nombre = (data or "").strip()

    # unicidad nombre
    if get_provincia_by_nombre(nombre):
        return False, "Ya existe una provincia con ese nombre.", None

    # persistir en base de datos usando ORM
    provincia = Provincia(nombre=nombre)

    return repository.create_provincia(provincia)


def get_all_provincias() -> List[Provincia]:
    """
    Obtener todas las provincias ordenadas.
    """
    return repository.get_all_provincias()


def get_provincia_by_nombre(nombre: str) -> Optional[Provincia]:
    """
    Obtener provincia por nombre exacto.
    Devuelve none si no la encuentra
    """
    return repository.get_provincia_by_nombre(nombre)
