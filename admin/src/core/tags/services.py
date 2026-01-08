from datetime import datetime, timedelta
from src.core.tags import repository 
from typing import Tuple, List, Dict, Optional
from src.core.database import db
from src.core.tags.models import Tag
from sqlalchemy.exc import IntegrityError
import unicodedata
import re

def search_tags(
    nombre: Optional[str] = None,
    slug: Optional[str] = None,
) -> List[Tag]:
    
    """
    Busca tags según filtros opcionales o devuelve todo.
    
    """
        
    return repository.search_tags(nombre, slug)


def search_tags_with_pagination(
    nombre: Optional[str] = None,
    slug: Optional[str] = None,
    page: int = 1,
    per_page: int = 10,
    sort: str = "nombre",
    order: str = "asc"
) -> Tuple[List[Tag], int, int, int]:
    """
    Busca tags con paginación y devuelve tags, total, page y per_page validados.
    Valida y sanitiza los parámetros de entrada.
    """
    # Validar y sanitizar parámetros de paginación
    try:
        page = int(page) if page is not None else 1
        if page < 1:
            page = 1
    except (ValueError, TypeError):
        page = 1

    try:
        per_page = int(per_page) if per_page is not None else 10
        if per_page < 1 or per_page > 100:  # Límite máximo para evitar sobrecarga
            per_page = 10
    except (ValueError, TypeError):
        per_page = 10

    # Sanitizar nombre
    nombre = nombre.strip() if nombre else None
    if nombre == "":
        nombre = None

    # Validar parámetros de ordenamiento
    valid_sorts = ["nombre", "fecha_creacion"]
    if sort not in valid_sorts:
        sort = "nombre"
    
    valid_orders = ["asc", "desc"]
    if order not in valid_orders:
        order = "asc"

    # Obtener total de tags que coinciden con los filtros
    total = repository.count_tags(nombre, slug)

    # Obtener tags paginados con ordenamiento
    tags = repository.search_tags_with_pagination(nombre, slug, page, per_page, sort, order)

    return tags, total, page, per_page


def nombre_exists(nombre: str) -> bool:
    """
    Retorna True si existe un tag con ese nombre sin importar mayus o minus.
    """
    if not nombre:
        return False
    n = nombre.strip().lower()
    tags = repository.get_all_tags_ordered_creation()
    nombres = list(map(lambda tag: tag.nombre.lower(), tags))
    if (n in nombres):
        return True
    return False


def create_tag(nombre: str) -> Tuple[bool, str, Optional[Tag]]:
    """
    data keys: nombre,slug
    Validaciones servidor:
      - todos los campos requeridos
      - el slug es autogenerado desde el nombre, unico, solo minusculas, sin espacios ni caracteres especiales
    
    """
    # campos
    nombre = (nombre or "").strip()

    slug = crearSlug(nombre)

    if not nombre:
        return False, "El nombre del tag es requerido", None
    
    if nombre_exists(nombre):
        return False, "Ya existe un tag con ese nombre.", None
    if not slug:
        return False, "El slug del tag es requerido", None
    

    # persistir en base de datos usando ORM
    tag = Tag(
        nombre=nombre,
        slug=slug,
    )

    return repository.create_tag(tag)

def get_all_tags_ordered_name() -> List[Tag]:
    """
    Obtener todos los tags ordenados por nombre.
    """
    return repository.get_all_tags_ordered_name()

def get_all_tags_ordered_creation() -> List[Tag]:
    """
    Obtener todos los tags ordenados por fecha de creacion.
    """
    return repository.get_all_tags_ordered_creation()

def get_tag_by_id(id: int) -> Optional[Tag]:
    """Obtiene un tag por su nombre, o None si no existe o está eliminado."""
    return repository.get_tag_by_id(id)

def get_tag(nombre: str) -> Optional[Tag]:
    """Obtiene un tag por su nombre, o None si no existe o está eliminado."""
    return repository.get_tag(nombre)

def delete_tag(tag_id: str) -> bool:
    tag = get_tag_by_id(tag_id)
    if not tag:
        return False
    return repository.delete_tag(tag)

def update_tag( tag_id: int , new_nombre: str) -> Tuple[bool, str, Optional[Tag]]:

    tag = get_tag_by_id(tag_id)
    if not tag:
        return False, "El tag a actualizar no existe.", None
    
    tag.nombre = new_nombre

    tag.slug = crearSlug(new_nombre)

    # Usar el objeto tag, no un diccionario
    return repository.update_tag(tag)


"""Obtengo el tag por id y si lo encuentra, lo actualiza de la base de datos, ademas de crear un nuevo slug."""


def get_id_by_name(nombre: str) -> Optional[int]:
    return repository.get_id_by_name(nombre)


"""Obtengo el tag por el nombre."""

def crearSlug(nombre:str):
    slug = nombre.lower().strip()
    slug = unicodedata.normalize("NFD", slug)
    slug = "".join(c for c in slug if unicodedata.category(c) != "Mn")
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[-\s]+", "-", slug)
    slug = slug.strip("-")

    return slug;
