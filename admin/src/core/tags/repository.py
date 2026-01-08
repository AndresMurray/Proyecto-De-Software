from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
from src.core.database import db
from src.core.tags.models import Tag
from sqlalchemy.exc import IntegrityError
from src.core.sitio_compuesto_por_tag import services 

def search_tags(
    nombre: Optional[str] = None,
    slug: Optional[str] = None,
    page: int = 1,
    per_page: int = 25
) -> List[Tag]:
    """
    Busca tags según filtros opcionales o devuelve todo.
    
    """
    query = db.session.query(Tag)

    if nombre:
        query = query.filter(Tag.nombre.ilike(f"%{nombre.strip()}%"))

    if slug:
        query = query.filter(Tag.slug.ilike(f"%{slug.strip()}%"))

    # Paginación
    query = query.offset((page - 1) * per_page).limit(per_page).all()
    return query


def search_tags_with_pagination(
    nombre: Optional[str] = None,
    slug: Optional[str] = None,
    page: int = 1,
    per_page: int = 25,
    sort: str = "nombre",
    order: str = "asc"
) -> List[Tag]:
    """
    Busca tags con filtros, paginación y ordenamiento.
    """
    query = db.session.query(Tag)
    
    # Aplicar filtros
    if nombre:
        query = query.filter(Tag.nombre.ilike(f"%{nombre.strip()}%"))
    
    if slug:
        query = query.filter(Tag.slug.ilike(f"%{slug.strip()}%"))
    
    # Aplicar ordenamiento
    if sort == "nombre":
        if order == "desc":
            query = query.order_by(Tag.nombre.desc())
        else:
            query = query.order_by(Tag.nombre.asc())
    elif sort == "fecha_creacion":
        if order == "desc":
            query = query.order_by(Tag.created_at.desc())
        else:
            query = query.order_by(Tag.created_at.asc())
    
    # Aplicar paginación
    offset = (page - 1) * per_page
    query = query.offset(offset).limit(per_page)
    
    return query.all()

def count_tags(
    nombre: Optional[str] = None,
    slug: Optional[str] = None,
) -> int:
    """
    Cuenta el número total de tags que coinciden con los filtros.
    """
    query = db.session.query(Tag)

    if nombre:
        query = query.filter(Tag.nombre.ilike(f"%{nombre.strip()}%"))

    if slug:
        query = query.filter(Tag.slug.ilike(f"%{slug.strip()}%"))

    return query.count()


def create_tag(tag: Tag) -> Tuple[bool, str, Optional[Tag]]:
    """
    Crea un nuevo tag en la base de datos.
    Retorna una tupla (exito: bool, mensaje: str, tag: Optional[Tag])
    """    

    # persistir en base de datos usando ORM
    try:
        db.session.add(tag)
        db.session.commit()
        db.session.refresh(tag)
        return True, "Tag creado correctamente.", tag
    except IntegrityError:
        db.session.rollback()
        return False, "Ya existe un tag con ese nombre.", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None

def get_all_tags_ordered_name() -> List[Tag]:
    """
    Obtener todos los tags ordenados por nombre.
    """
    return db.session.query(Tag).order_by(Tag.nombre).all()

def get_all_tags_ordered_creation() -> List[Tag]:
    """
    Obtener todos los tags ordenados por fecha de creacion.
    """
    return db.session.query(Tag).order_by(Tag.created_at).all()

def get_tag(tag_nombre: str) -> Optional[Tag]:
    return db.session.query(Tag).filter(Tag.nombre == tag_nombre).first()

def get_tag_by_id(id: int) -> Optional[Tag]:
    return db.session.query(Tag).filter(Tag.id == id).first()

def delete_tag(tag: Tag) -> Tuple[bool, str]:
    """
    Eliminar tag .
    """
    sitios = services.fetch_sitio_by_tag(tag.id)
    if sitios:
        return False, "No se puede eliminar el tag, ya que está asociado a un sitio."
    else:
        try:
            db.session.delete(tag)
            db.session.commit()
            return True, "Tag eliminado correctamente."
        except Exception as e:
            db.session.rollback()
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)

            if "dependency rule" in error_msg.lower():
                return False, f"No se puede eliminar el tag '{tag.nombre}' porque está siendo referenciado por otros registros en la base de datos."
            else:
                return False, f"Error de integridad: El tag '{tag.nombre}' no se puede eliminar debido a restricciones de la base de datos."

def update_tag(tag: Tag) -> Tuple[bool, str, Optional[Tag]]:
    """
    Actualiza un tag.
    """
    try:
        db.session.commit()
        db.session.refresh(tag)
        return True, "Tag actualizado correctamente.", tag
    except IntegrityError:
        db.session.rollback()
        return False, "Ya existe un tag con ese nombre.", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al actualizar: {e}", None