from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


db = SQLAlchemy()


def init_db(app):
    db.init_app(app)
    return db


def reset_db():
    # Importar todos los modelos para asegurar que estén registrados en Base.metadata
    from src.core.provincias.models import Provincia
    from src.core.ciudades.models import Ciudad
    from src.core.categorias.models import Categoria
    from src.core.sitios_historicos.models import SitioHistorico
    from src.core.feature_flags.models import FeatureFlag

    # Borra todas las tablas existentes
    Base.metadata.drop_all(bind=db.engine)

    # Crea todas las tablas conocidas hasta este punto
    Base.metadata.create_all(bind=db.engine)


def seed_db():
    print("Creando db")
    from src.core.rol_permisos import seeds as seeds_rol_permisos
    from src.core.roles import seeds as seeds_roles
    from src.core.rol_tiene_permisos import seeds as seeds_rol_tiene_permisos
    from src.core.provincias import seeds as seeds_provincias
    from src.core.ciudades import seeds as seeds_ciudades
    from src.core.categorias import seeds as seeds_categorias
    from src.core.feature_flags import seeds as seeds_feature_flags
    from src.core.imagen_sitio.models import ImagenSitio  # ← Agregar esto

    from src.core.sitios_historicos import seeds as seeds_sitioshistoricos
    from src.core.tags import seeds as seeds_tags
    from src.core.sitio_compuesto_por_tag import seeds as seeds_sitio_compuesto_por_tag
    from src.core.sitio_se_compone_categoria import (
        seeds as seeds_sitio_se_compone_categoria,
    )
    from src.core.usuarios import seeds as seeds_usuarios
    from src.core.historial_sitio import seeds as seeds_historial_sitio
    from src.core.categorias import seeds as seeds_categories
    from src.core.provincias import seeds as seeds_provincias
    from src.core.ciudades import seeds as seeds_ciudades
    import src.core.reseñas.seeds as seeds_reseñas
    import src.core.usuario_tiene_sitios_favoritos.seeds as seeds_usuario_tiene_sitios_favoritos

    seeds_rol_permisos.run()
    seeds_roles.run()
    seeds_provincias.run()
    seeds_ciudades.run()
    seeds_categorias.run()
    seeds_feature_flags.run()
    seeds_usuarios.run()
    seeds_tags.run()
    seeds_sitioshistoricos.run()
    seeds_historial_sitio.run()
    seeds_sitio_se_compone_categoria.run()
    seeds_sitio_compuesto_por_tag.run()
    seeds_rol_tiene_permisos.run()
    seeds_reseñas.run()
    seeds_usuario_tiene_sitios_favoritos.run()

    print("db creada")


class Base(DeclarativeBase):
    pass
