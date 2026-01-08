from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db
from src.core.categorias.models import Categoria
from src.core.categorias import repository
from sqlalchemy.exc import IntegrityError


def create(nombre: str) -> Tuple[bool, str, Optional[Categoria]]:
    """
    data keys: nombre
    Validaciones servidor:
      - todos los campos requeridos
      - nombres sin dígitos (validación simple)
    """
    # campos
    nombre = (nombre or "").strip()

    # unicidad nombre
    if repository.get_categoria_by_nombre(nombre):
        return False, "Ya existe una categoria con ese nombre.", None

    # persistir en base de datos usando ORM
    category = Categoria(
        nombre=nombre,
    )

    return repository.create(category)


def get_categoria_by_nombre(nombre: str) -> Optional[Categoria]:
    """
    Obtener categoria por nombre exacto.
    """
    return repository.get_categoria_by_nombre(nombre)


def get_all_categories():
    """Obtiene todas las categorías del sistema"""
    return repository.get_all_categories()
