import jwt
from flask import request, jsonify, current_app
from functools import wraps


def get_token_from_request():
    """Extrae el token JWT del request, priorizando cookies sobre Authorization header"""
    # Priorizar cookies
    token = request.cookies.get("access_token")
    if token:
        return token

    # Fallback a Authorization header si no hay cookies
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header.split(" ")[1]

    return None


def get_current_user():
    """Obtiene el usuario actual desde el token JWT"""
    try:
        token = get_token_from_request()
        if not token:
            return None

        secret = current_app.config.get("SECRET_KEY", "dev-secret-key-change-me")
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        print("payload:", payload)
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None


# Decorador para requerir JWT en endpoints
def require_jwt(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return {"error": "Authentication required"}, 401

        try:
            secret = current_app.config.get("SECRET_KEY", "dev-secret-key-change-me")
            payload = jwt.decode(token, secret, algorithms=["HS256"])
            request.user = payload  # puedes acceder a request.user en el endpoint
        except jwt.ExpiredSignatureError:
            return {"error": "Token expirado"}, 401
        except jwt.InvalidTokenError:
            return {"error": "Token inválido"}, 401
        return f(*args, **kwargs)

    return decorated
