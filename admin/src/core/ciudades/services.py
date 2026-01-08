from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
from src.core.database import db
from src.core.ciudades.models import Ciudad
from src.core.provincias import get_provincia_by_nombre
from sqlalchemy.exc import IntegrityError
from src.core.ciudades import repository


def create_city(data: Dict) -> Tuple[bool, str, Optional[Ciudad]]:
    """
    data keys: nombre, nombre_provincia
    Validaciones servidor:
      - todos los campos requeridos
      - provincia debe existir
      - unicidad ciudad+provincia
    """
    # campos
    nombre = (data.get("nombre") or "").strip()
    nombre_provincia = (data.get("nombre_provincia") or "").strip()

    if not nombre:
        return False, "El nombre de la ciudad es requerido", None

    if not nombre_provincia:
        return False, "La provincia es requerida", None

    provincia = get_provincia_by_nombre(nombre_provincia)
    if not provincia:
        return False, f"La provincia '{nombre_provincia}' no existe", None

    # Verificar unicidad (ciudad + provincia)
    ciudad_existente = repository.verify_unicity(nombre, nombre_provincia)
    if not ciudad_existente:
        return False, f"Ya existe la ciudad '{nombre}' en '{nombre_provincia}'", None

    return repository.create_city(
        {"nombre": nombre, "nombre_provincia": nombre_provincia}
    )


def get_city_by_nombre(nombre: str, nombre_provincia: str) -> Optional[Ciudad]:
    """Devuelve el objeto Ciudad por nombre y provincia, o None si no existe."""
    return repository.get_city_by_nombre(nombre, nombre_provincia)


def get_all_cities():
    return repository.get_all_cities()
