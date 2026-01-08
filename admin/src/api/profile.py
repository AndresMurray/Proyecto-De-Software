from flask_restful import Resource
from flask import request
from src.core.usuarios import services as usuarios_service
from src.api.helpers.jwt_helper import require_jwt, get_current_user


class ProfileResource(Resource):
    """Recurso para obtener y actualizar el perfil del usuario autenticado"""

    @require_jwt
    def get(self):
        """GET /api/profile/me - Obtener perfil del usuario autenticado"""
        payload = get_current_user()
        if not payload:
            return {"error": "Token inválido o ausente"}, 401

        user_id = payload.get("user_id")
        usuario = usuarios_service.get_user(user_id)

        if not usuario:
            return {"error": "Usuario no encontrado"}, 404
        print(
            f"Usuario encontrado: {usuario.email}, ID: {usuario.id}. Nombre: {usuario.nombre}, Apellido: {usuario.apellido}, Activo: {usuario.activo}"
        )
        return {
            "user_id": usuario.id,
            "email": usuario.email,
            "nombre": usuario.nombre,
            "apellido": usuario.apellido,
            "activo": usuario.activo,
            "foto": payload.get("foto")
        }, 200

    @require_jwt
    def put(self):
        """PUT /api/profile/me - Actualizar perfil del usuario autenticado"""
        payload = get_current_user()
        if not payload:
            return {"error": "Token inválido o ausente"}, 401

        user_id = payload.get("user_id")
        data = request.get_json()

        nombre = data.get("nombre", "").strip()
        apellido = data.get("apellido", "").strip()

        # Usar el servicio para actualizar
        success, message, usuario = usuarios_service.update_profile(
            user_id, nombre, apellido
        )

        if not success:
            return {"error": message}, 400

        return {
            "message": "Perfil actualizado exitosamente",
            "user": {
                "user_id": usuario.id,
                "email": usuario.email,
                "nombre": usuario.nombre,
                "apellido": usuario.apellido,
            },
        }, 200
