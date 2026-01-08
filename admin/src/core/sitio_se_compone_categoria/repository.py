from src.core.sitio_se_compone_categoria.models import SitioSeComponeCategoria
from src.core.database import db


def create_sitio_categoria(sitio_id, categoria_nombre):
    obj = SitioSeComponeCategoria(sitio_id=sitio_id, categoria_nombre=categoria_nombre)
    db.session.add(obj)
    db.session.commit()
    return obj


def get_categorias_by_sitio(sitio_id):
    return db.session.query(SitioSeComponeCategoria).filter_by(sitio_id=sitio_id).all()


def get_sitios_by_categoria(categoria_nombre):
    return (
        db.session.query(SitioSeComponeCategoria)
        .filter_by(categoria_nombre=categoria_nombre)
        .all()
    )


def delete_sitio_categoria(sitio_id, categoria_nombre):
    obj = (
        db.session.query(SitioSeComponeCategoria)
        .filter_by(sitio_id=sitio_id, categoria_nombre=categoria_nombre)
        .first()
    )
    if obj:
        db.session.delete(obj)
        db.session.commit()
        return True
    return False
