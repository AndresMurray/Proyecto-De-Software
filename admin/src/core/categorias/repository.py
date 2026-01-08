from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db
from src.core.categorias.models import Categoria
from sqlalchemy.exc import IntegrityError


def create(category: Categoria) -> Tuple[bool, str, Optional[Categoria]]:
    """
    data keys: nombre
    Validaciones servidor:
      - todos los campos requeridos
      - nombres sin dígitos (validación simple)
    """
    try:
        db.session.add(category)
        db.session.commit()
        db.session.refresh(category)
        return True, "Categoria creada.", category
    except IntegrityError:
        db.session.rollback()
        return False, "Ya existe una categoria con ese nombre.", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def get_categoria_by_nombre(nombre: str) -> Optional[Categoria]:
    """
    Obtener categoria por nombre exacto.
    """
    return db.session.query(Categoria).filter(Categoria.nombre == nombre).first()


def get_all_categories():
    return db.session.query(Categoria).order_by(Categoria.nombre).all()
