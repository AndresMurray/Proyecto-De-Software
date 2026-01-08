from flask_restful import Resource, reqparse
from flask import request
from marshmallow import ValidationError
from src.api.helpers.jwt_helper import require_jwt, get_current_user
from src.core.usuarios import get_user
from src.api.schemas.sites import schema_many
from src.core.usuario_tiene_sitios_favoritos.models import UsuarioTieneSitioFavorito
from src.api.helpers.helpers import parse_pagination_args
from src.core.usuario_tiene_sitios_favoritos import get_paginated_favourites
from src.core import usuarios
from src.core import usuario_tiene_sitios_favoritos


class FavouritesListResource(Resource):

    @require_jwt
    def get(self):
        """Lista los sitios favoritos del usuario autenticado con paginación."""
        try:
            # Obtener el usuario actual desde el JWT
            current_user = get_current_user()
            if not current_user:
                return {
                    "error": {
                        "code": "unauthorized",
                        "message": "Usuario no encontrado",
                    }
                }, 401

            # Parsear parámetros de paginación
            page, per_page = parse_pagination_args()
            print(f"DEBUG: page={page}, per_page={per_page}")

            # Obtener favoritos paginados desde el repositorio
            user_id = current_user["user_id"]
            print(f"DEBUG: user_id = {user_id}")
            favoritos, total = get_paginated_favourites(user_id, page, per_page)

            # Serializar los sitios favoritos usando el mismo schema que sites
            data = schema_many.dump(favoritos)
            meta = {
                "count": len(data),
                "page": page,
                "per_page": per_page,
                "total": total,
            }
            print(data)
            return {"meta": meta, "data": data}, 200
        except Exception as e:
            print(f"ERROR in favourites endpoint: {str(e)}")
            import traceback

            traceback.print_exc()
            return {"error": {"code": "internal_error", "message": str(e)}}, 500


class FavouriteResource(Resource):

    @require_jwt
    def put(self, site_id):
        """Agrega un sitio a los favoritos del usuario autenticado.
        Y si ya lo tiene como favorito, no hace nada.
        Recibe el id del sitio por parametro de ruta"""
        if not site_id:
            return {
                "error": {"code": "bad_request", "message": "site_id es requerido"}
            }, 400
        try:
            current_user = get_current_user()
            if not current_user:
                return {
                    "error": {
                        "code": "unauthorized",
                        "message": "Usuario no encontrado",
                    }
                }, 401

            user = current_user["email"]
            if not user:
                return {
                    "error": {"code": "not_found", "message": "Usuario no encontrado"}
                }, 404
            usuario = usuarios.get_by_email(user)
            if not usuario:
                return {
                    "error": {"code": "not_found", "message": "Usuario no encontrado"}
                }, 404
            usuario_id = usuario.id
            favorito_existente = usuario_tiene_sitios_favoritos.add_favourite_user(
                usuario_id, site_id
            )
            if favorito_existente:
                return {"message": "El sitio ya es favorito"}, 200
            # Verificar si ya es favorito

            return {"message": "Sitio agregado a favoritos"}, 201
        except Exception as e:
            print(f"ERROR in add favourite endpoint: {str(e)}")
            import traceback

            traceback.print_exc()
            return {"error": {"code": "internal_error", "message": str(e)}}, 500

    @require_jwt
    def delete(self, site_id):
        """Elimina un sitio de los favoritos del usuario autenticado.
        Si no existe, no hace nada.
        Recibe el id del sitio por parametro de ruta"""
        if not site_id:
            return {
                "error": {"code": "bad_request", "message": "site_id es requerido"}
            }, 400
        try:
            current_user = get_current_user()
            if not current_user:
                return {
                    "error": {
                        "code": "unauthorized",
                        "message": "Usuario no encontrado",
                    }
                }, 401

            user = current_user["email"]
            if not user:
                return {
                    "error": {"code": "not_found", "message": "Usuario no encontrado"}
                }, 404
            usuario = usuarios.get_by_email(user)
            if not usuario:
                return {
                    "error": {"code": "not_found", "message": "Usuario no encontrado"}
                }, 404
            usuario_id = usuario.id

            usuario_tiene_sitios_favoritos.delete_favourite_user(usuario_id, site_id)
            return {"message": "Sitio eliminado de favoritos"}, 200
        except Exception as e:
            print(f"ERROR in delete favourite endpoint: {str(e)}")
            import traceback

            traceback.print_exc()
            return {"error": {"code": "internal_error", "message": str(e)}}, 500
