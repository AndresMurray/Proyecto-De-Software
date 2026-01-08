from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
from sqlalchemy.orm import joinedload, subqueryload
from sqlalchemy.exc import IntegrityError
from ..sitios_historicos.models import SitioHistorico
from ..database import db
from ..tags.models import Tag
from .models import UsuarioTieneSitioFavorito


def check_favourite_exists(user_id: int, site_id: int) -> bool:
    """
    Verifica si un sitio ya está en los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio.
    :return: True si el sitio está en favoritos, False en caso contrario.
    """

    favourite = (
        db.session.query(UsuarioTieneSitioFavorito)
        .filter_by(usuario_id=user_id, sitio_id=site_id)
        .first()
    )
    return favourite is not None


def add_favourite_user(user_id: int, site_id: int):
    """
    Agrega un sitio a los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio a agregar a favoritos.
    :return: None
    """
    nuevo_favorito = UsuarioTieneSitioFavorito(usuario_id=user_id, sitio_id=site_id)
    try:
        db.session.add(nuevo_favorito)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            "Error al agregar el sitio a favoritos. Verifique los IDs proporcionados."
        )


def get_favourite_sites_user(user_id: int) -> List[SitioHistorico]:
    """
    Obtiene los sitios favoritos de un usuario.

    :param user_id: ID del usuario.
    :return: Lista de sitios favoritos del usuario.
    """
    favoritos = (
        db.session.query(UsuarioTieneSitioFavorito)
        .options(
            joinedload(UsuarioTieneSitioFavorito.sitio).joinedload(
                SitioHistorico.ciudad
            ),
            subqueryload(UsuarioTieneSitioFavorito.sitio).subqueryload(
                SitioHistorico.categorias_asociadas
            ),
        )
        .filter_by(usuario_id=user_id)
        .all()
    )

    sitios: List[SitioHistorico] = [
        fav.sitio for fav in favoritos if fav.sitio is not None
    ]
    return sitios


def get_paginated_favourites(
    user_id: int, page: int, per_page: int
) -> Tuple[List[SitioHistorico], int]:
    """
    Obtiene los sitios favoritos de un usuario con paginación.

    :param user_id: ID del usuario.
    :param page: Número de página.
    :param per_page: Cantidad de elementos por página.
    :return: Una tupla con la lista de sitios favoritos y el total de favoritos.
    """
    query = (
        db.session.query(UsuarioTieneSitioFavorito)
        .options(
            joinedload(UsuarioTieneSitioFavorito.sitio).joinedload(
                SitioHistorico.ciudad
            ),
            joinedload(UsuarioTieneSitioFavorito.sitio).joinedload(
                SitioHistorico.categorias_asociadas
            ),
        )
        .filter_by(usuario_id=user_id)
    )

    total = query.count()
    favoritos = query.offset((page - 1) * per_page).limit(per_page).all()

    sitios: List[SitioHistorico] = [
        fav.sitio for fav in favoritos if fav.sitio is not None
    ]
    return sitios, total


def delete_favourite_user(user_id: int, site_id: int):
    """
    Elimina un sitio de los favoritos de un usuario.

    :param user_id: ID del usuario.
    :param site_id: ID del sitio a eliminar de favoritos.
    :return: None
    """
    favorito = (
        db.session.query(UsuarioTieneSitioFavorito)
        .filter_by(usuario_id=user_id, sitio_id=site_id)
        .first()
    )
    if favorito:
        try:
            db.session.delete(favorito)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
