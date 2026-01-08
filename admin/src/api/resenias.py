from flask_restful import Resource, reqparse
from flask import request
from marshmallow import ValidationError
from src.core import reseñas
from src.core import sitios_historicos
from src.core import feature_flags as feature_flags_core
from src.api.helpers.helpers import parse_pagination_args, require_json
from src.api.schemas.resenia import ReseniaSchema
from src.api.helpers.jwt_helper import require_jwt, get_current_user
from src.core.database import db


# Nuevo recurso para verificar si el usuario tiene una reseña en un sitio
class UserReviewCheckResource(Resource):
    @require_jwt
    def get(self, site_id):
        """
        Verificar si el usuario actual ya tiene una reseña para este sitio.
        Retorna: {"has_review": true/false, "review_id": id o null}
        """
        user = get_current_user()
        if not user or "user_id" not in user:
            return {"error": "Usuario no autenticado"}, 401

        user_id = user["user_id"]
        existing_review = reseñas.get_reseña_by_user_and_site(user_id, site_id)

        if existing_review:
            return {"has_review": True, "review_id": existing_review.id}, 200
        else:
            return {"has_review": False, "review_id": None}, 200


# Nuevo recurso para listar reseñas de un sitio
class SiteReseniaListResource(Resource):

    def get(self, site_id):
        """
        Obtener reseñas de un sitio.
        Solo muestra reseñas aprobadas (para todos los usuarios, autenticados o no).
        """
        page, per_page = parse_pagination_args()

        # SIEMPRE mostrar solo reseñas aprobadas
        items, total = reseñas.get_reseñas_by_site(
            site_id, page=page, per_page=per_page, solo_aprobadas=True  # Siempre True
        )

        schema_many = ReseniaSchema(many=True)
        data = schema_many.dump(items)

        meta = {
            "count": len(data),
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }
        return {"meta": meta, "data": data}

    @require_json
    @require_jwt
    def post(self, site_id):
        # Verificar si las reseñas están habilitadas
        flag = feature_flags_core.get_flag("reviews_enabled")
        if flag and not flag.estado:
            return {
                "error": "Las reseñas están temporalmente deshabilitadas"
            }, 403
        
        json_data = request.get_json(force=False, silent=False)
        try:
            # Forzamos que la reseña se cree para el site_id de la URL
            json_data["id_sitio"] = site_id
            # Extraer id_persona del JWT
            user = get_current_user()
            if not user or "user_id" not in user:
                return {"error": "Usuario no autenticado"}, 401

            user_id = user["user_id"]
            json_data["id_persona"] = user_id

            # Verificar si el usuario ya tiene una reseña para este sitio
            existing_review = reseñas.get_reseña_by_user_and_site(user_id, site_id)
            if existing_review:
                return {
                    "error": "Ya has creado una reseña para este sitio. Solo puedes tener una reseña por sitio."
                }, 400

            # Crear schema con sesión
            schema = ReseniaSchema(session=db.session)
            reseña_obj = schema.load(json_data)

            # Asignar estado por defecto
            reseña_obj.estado = "Pendiente"

        except ValidationError as err:
            return {"errors": err.messages}, 400
        # Persistir usando el repository
        ok, msg, obj = reseñas.create_reseña(schema.dump(reseña_obj))
        if not ok:
            return {"error": msg}, 400
        return schema.dump(obj), 201


class SiteReseniaResource(Resource):
    """Recurso para operaciones sobre una reseña en particular.

    Ruta: /api/sites/<site_id>/reviews/<review_id>
    """

    @require_jwt
    def get(self, site_id, review_id):
        # Buscar reseña por id
        reseña = reseñas.get_reseña_by_id(review_id)
        if not reseña:
            return {"error": {"code": "not_found", "message": "Review not found"}}, 404
        # Verificar que la reseña pertenezca al sitio indicado
        try:
            # algunos modelos pueden usar id_sitio o site_id; usar la propiedad adecuada
            belongs = (
                getattr(reseña, "id_sitio", None) == site_id
                or getattr(reseña, "site_id", None) == site_id
            )
        except Exception:
            belongs = False
        if not belongs:
            return {
                "error": {
                    "code": "not_found",
                    "message": "Review not found for this site",
                }
            }, 404

        schema = ReseniaSchema()
        return schema.dump(reseña), 200

    @require_json
    @require_jwt
    def put(self, site_id, review_id):
        """Permite al usuario editar su propia reseña."""
        # Verificar si las reseñas están habilitadas
        flag = feature_flags_core.get_flag("reviews_enabled")
        if flag and not flag.estado:
            return {
                "error": "Las reseñas están temporalmente deshabilitadas"
            }, 403
        
        try:
            # Verificar que la reseña existe
            reseña = reseñas.get_reseña_by_id(review_id)
            if not reseña:
                return {"error": "Reseña no encontrada"}, 404

            # Verificar que pertenece al sitio indicado
            if reseña.id_sitio != site_id:
                return {"error": "Reseña no encontrada para este sitio"}, 404

            # Verificar que el usuario es el dueño de la reseña
            user = get_current_user()
            if not user or "user_id" not in user:
                return {"error": "Usuario no autenticado"}, 401

            if reseña.id_persona != user["user_id"]:
                return {"error": "No tienes permiso para editar esta reseña"}, 403

            # Obtener datos del request
            json_data = request.get_json()

            # Solo permitir editar descripcion y puntuacion
            if "descripcion" in json_data:
                if not json_data["descripcion"] or len(json_data["descripcion"]) < 3:
                    return {
                        "error": "La descripción debe tener al menos 3 caracteres"
                    }, 400
                if len(json_data["descripcion"]) > 255:
                    return {
                        "error": "La descripción no puede exceder 255 caracteres"
                    }, 400
                reseña.descripcion = json_data["descripcion"]

            if "puntuacion" in json_data:
                try:
                    puntuacion = int(json_data["puntuacion"])
                    if puntuacion < 1 or puntuacion > 5:
                        return {"error": "La puntuación debe estar entre 1 y 5"}, 400
                    reseña.puntuacion = puntuacion
                except (ValueError, TypeError):
                    return {"error": "La puntuación debe ser un número"}, 400

            # Si se edita una reseña aprobada, volver a estado pendiente
            if reseña.aprobada:
                reseña.aprobada = False
                reseña.estado = "Pendiente"

            # Guardar cambios
            reseñas.update_reseña(reseña)

            schema = ReseniaSchema()
            return schema.dump(reseña), 200

        except ValidationError as err:
            return {"errors": err.messages}, 400
        except Exception as e:
            db.session.rollback()
            return {"error": str(e)}, 500

    @require_jwt
    def delete(self, site_id, review_id):
        """Elimina una reseña. Puede ser eliminada por el dueño o por un admin."""
        try:
            # Verificar que la reseña existe
            reseña = reseñas.get_reseña_by_id(review_id)
            if not reseña:
                return {"error": "Reseña no encontrada"}, 404

            # Verificar que pertenece al sitio indicado
            if reseña.id_sitio != site_id:
                return {"error": "Reseña no encontrada para este sitio"}, 404

            # Me traigo el usuario para luego verificar si es dueño, primero verifico si existe el campo id
            user = get_current_user()
            if not user or "user_id" not in user:
                return {"error": "Usuario no autenticado"}, 401

            # Permitir eliminar si es el dueño de la reseña
            is_owner = reseña.id_persona == user["user_id"]

            if not is_owner:
                return {"error": "No tienes permiso para eliminar esta reseña"}, 403

            # Eliminar reseña
            ok, msg = reseñas.delete_reseña(review_id)
            if not ok:
                return {"error": msg}, 400

            return {"message": "Reseña eliminada correctamente"}, 200

        except Exception as e:
            return {"error": str(e)}, 500


class UserReseniaListResource(Resource):
    @require_jwt
    def get(self):
        """Obtener lista de reseñas del usuario autenticado."""
        user = get_current_user()
        if not user or "user_id" not in user:
            return {"error": "Usuario no autenticado"}, 401

        user_id = user["user_id"]

        # Obtener reseñas del usuario
        items = reseñas.get_reseñas_by_user(user_id)
        schema_many = ReseniaSchema(many=True)
        data = schema_many.dump(items)
        # Enriquecer cada reseña con el nombre del sitio
        for r in data:
            sitio = sitios_historicos.get_sitio_service(
                r["id_sitio"]
            )  # O como sea tu método
            r["sitio_nombre"] = sitio.nombre if sitio else "Sitio desconocido"
        return {"data": data}, 200
