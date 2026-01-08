from src.core.sitio_compuesto_por_tag.models import Sitio_compuesto_por_tag
from src.core.database import db


def create(sitio_id, tag_id):
    """
    Asigna un tag a un sitio.
    """

    sitio_compuesto_por_tag = Sitio_compuesto_por_tag(sitio_id=sitio_id, tag_id=tag_id)
    db.session.add(sitio_compuesto_por_tag)
    db.session.commit()
    db.session.refresh(sitio_compuesto_por_tag)
    return sitio_compuesto_por_tag


def fetch_tags_by_sitio(sitio_id):
    """Busca los tags asignados a un sitio especifico"""
    return (
        db.session.query(Sitio_compuesto_por_tag)
        .filter(Sitio_compuesto_por_tag.sitio_id == sitio_id)
        .all()
    )


def fetch_sitio_by_tag(tag_id):
    """Busca los sitios asignados a un tag especifico"""
    return (
        db.session.query(Sitio_compuesto_por_tag)
        .filter(Sitio_compuesto_por_tag.tag_id == tag_id)
        .all()
    )


def delete_tag(sitio_id, tag_id):
    """Elimina la relacion de un tag con un sitio"""
    relacion = (
        db.session.query(Sitio_compuesto_por_tag)
        .filter(
            Sitio_compuesto_por_tag.sitio_id == sitio_id,
            Sitio_compuesto_por_tag.tag_id == tag_id,
        )
        .first()
    )
    if relacion:
        db.session.delete(relacion)
        db.session.commit()
        return True
    return False
