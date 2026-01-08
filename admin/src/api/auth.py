import os
from random import randbytes
from src.api.helpers.helpers import _is_safe_next
from flask_restful import Resource
from flask import (
    request,
    jsonify,
    make_response,
    current_app,
    session,
    url_for,
    redirect,
)
import jwt
import datetime
from src.core import usuarios
from src.web.config import config
from urllib.parse import quote, unquote
from src.core.extensions import oauth
from src.api.helpers.jwt_helper import require_jwt, get_current_user
import requests
import json
from oauthlib.oauth2 import WebApplicationClient

SECRET_KEY = (
    config["production"].SECRET_KEY
    if hasattr(config["production"], "SECRET_KEY")
    else "dev-secret-key"
)
DURATION_ACCESS_COOKIE = 2 * 60 * 60  # 2 hours in seconds

GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"


def get_google_provider_cfg():
    return requests.get(GOOGLE_DISCOVERY_URL).json()


client = WebApplicationClient(config["development"].GOOGLE_CLIENT_ID)


class AuthResource(Resource):
    def post(self):
        data = request.get_json(force=False, silent=False)
        email = data.get("user")
        password = data.get("password")
        user, permisos, msg = usuarios.authenticate(email, password)
        if not user:
            return {"error": msg or "Credenciales inválidas"}, 401
        payload = {
            "user_id": user.id,
            "email": user.email,
            "foto": None,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2),
        }
        secret = current_app.config.get("SECRET_KEY", "dev-secret-key-change-me")
        token = jwt.encode(payload, secret, algorithm="HS256")
        resp = make_response(
            {
                "email": user.email,
                "id": user.id,
                "nombre": user.nombre,
                "apellido": user.apellido,
            }
        )
        resp.headers.add(
            "Set-Cookie",
            # Cookie HttpOnly para JWT; permitir envío cross-site
            f"access_token={token}; Path=/; Max-Age={DURATION_ACCESS_COOKIE}; HttpOnly; Secure; SameSite=None",
        )

        return resp

    # GET /api/auth -> verify token and return current user info if valid
    def get(self):
        from src.api.helpers.jwt_helper import get_current_user

        payload = get_current_user()
        if not payload:
            return {"error": "Token inválido o ausente"}, 401
        # Return user info with nombre and apellido
        usuario = usuarios.get_user(payload.get("user_id"))
        if not usuario:
            return {"error": "Usuario no encontrado"}, 404

        return {
            "user": {
                "user_id": usuario.id,
                "email": usuario.email,
                "nombre": usuario.nombre,
                "apellido": usuario.apellido,
                "foto": payload.get("foto"),
            }
        }, 200


class AuthLogoutResource(Resource):

    @require_jwt
    def post(self):
        resp = make_response(
            {
                "message": "Sesión cerrada exitosamente",
                "status": "success",
                "timestamp": datetime.datetime.utcnow().isoformat(),
            }
        )
        resp.headers.add(
            "Set-Cookie",
            f"access_token=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=None",
        )
        return resp

class GoogleLoginResource(Resource):
    """Inicia el flujo de login con Google OAuth2."""

    def get(self):
        # Decodificar 'next' ingresado por el SPA (viene con encodeURIComponent)
        raw_next = request.args.get("next", "/")
        try:
            decoded_next = unquote(raw_next)
        except Exception:
            decoded_next = raw_next or "/"
        # Validar y normalizar
        if not _is_safe_next(decoded_next):
            decoded_next = "/"
        session["next_url"] = decoded_next
        redirect_uri = url_for("auth_callback", _external=True)
        return oauth.google.authorize_redirect(redirect_uri)


class AuthCallbackResource(Resource):
    """Callback de Google OAuth2 para completar el login."""

    def get(self):
        code = request.args.get("code")
        google_provider_cfg = get_google_provider_cfg()
        token_endpoint = google_provider_cfg["token_endpoint"]
        token_url, headers, body = client.prepare_token_request(
            token_endpoint,
            authorization_response=request.url,
            redirect_url=request.base_url,
            code=code,
        )
        token_response = requests.post(
            token_url,
            headers=headers,
            data=body,
            auth=(
                current_app.config["GOOGLE_CLIENT_ID"],
                current_app.config["GOOGLE_CLIENT_SECRET"],
            ),
        )
        # Parse the tokens!
        client.parse_request_body_response(json.dumps(token_response.json()))

        userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
        uri, headers, body = client.add_token(userinfo_endpoint)
        userinfo_response = requests.get(uri, headers=headers, data=body)
        if userinfo_response.json().get("email_verified"):
            unique_id = userinfo_response.json()["sub"]
            users_email = userinfo_response.json()["email"]
            picture = userinfo_response.json()["picture"]
            users_name = userinfo_response.json()["given_name"]
            users_last_name = userinfo_response.json()["family_name"]
        else:
            return "User email not available or not verified by Google.", 400
        print("hola", userinfo_response.json())
        user = usuarios.get_by_email(email=users_email or "")

        if not user:
            ok, mensaje, user = usuarios.create_user(
                {
                    "nombre": users_name,
                    "apellido": users_last_name,
                    "email": users_email,
                    "activo": True,
                    "rol": "usuario publico",
                    "password": str(randbytes(32))[:72],
                }
            )
        payload = {
            "user_id": user.id,
            "email": user.email,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "foto": picture,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2),
        }
        secret = current_app.config.get("SECRET_KEY", "dev-secret-key-change-me")
        token = jwt.encode(payload, secret, algorithm="HS256")
        next_url = session.pop("next_url", "/") or "/"
        frontend_url_config = current_app.config.get('FRONTEND_URL', 'http://127.0.0.1:5173')
        resp = make_response(
            redirect(
                f"{frontend_url_config}/auth/callback?next=" + quote(next_url)
            )
        )

        resp.headers.add(
            "Set-Cookie",
            f"access_token={token}; Path=/; Max-Age={DURATION_ACCESS_COOKIE}; HttpOnly; Secure; SameSite=None",
        )
        return resp
