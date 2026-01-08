from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
from src.core.database import db
from src.core.ciudades.models import Ciudad
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_


def create_city(data: Dict) -> Tuple[bool, str, Optional[Ciudad]]:
    """
    data keys: nombre, nombre_provincia
    Validaciones servidor:
      - todos los campos requeridos
      - provincia debe existir
      - unicidad ciudad+provincia
    """
    try:
        # persistir en base de datos usando ORM
        city = Ciudad(nombre=data["nombre"], nombre_provincia=data["nombre_provincia"])

        db.session.add(city)
        db.session.commit()
        db.session.refresh(city)
        return True, "Ciudad creada exitosamente", city

    except IntegrityError:
        db.session.rollback()
        return False, "Error de integridad al crear ciudad", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def verify_unicity(nombre: str, nombre_provincia: str) -> bool:
    ciudad_existente = (
        db.session.query(Ciudad)
        .filter(
            Ciudad.nombre.ilike(nombre), Ciudad.nombre_provincia == nombre_provincia
        )
        .first()
    )
    return ciudad_existente is None


def get_city(city_id: int) -> Optional[Ciudad]:
    return db.session.query(Ciudad).filter(Ciudad.id == city_id).first()


def get_all_cities():
    return db.session.query(Ciudad).order_by(Ciudad.nombre).all()


def get_city_by_nombre(nombre: str, nombre_provincia: str) -> Optional[Ciudad]:
    return (
        db.session.query(Ciudad)
        .filter(
            Ciudad.nombre.ilike(nombre), Ciudad.nombre_provincia == nombre_provincia
        )
        .first()
    )
