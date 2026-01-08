from functools import wraps
from flask import request, abort, jsonify
from marshmallow import ValidationError

# Import web handlers to render HTML for browser requests when needed.
# This import is safe because `src.web.handlers.error` is a small module
# that only depends on Flask's `render_template` and dataclasses.
from src.web.handlers import error as web_error


def require_json(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.method in ("POST", "PUT", "PATCH"):
            ct = (request.content_type or "").lower()
            if not ct.startswith("application/json"):
                abort(415, description="Content-Type must be application/json")
        return f(*args, **kwargs)

    return wrapper


def parse_pagination_args(default_page=1, default_per_page=20, max_per_page=100):
    page = request.args.get("page", default=default_page, type=int)
    per_page = request.args.get("per_page", default=default_per_page, type=int)
    if page is None or page < 1:
        page = default_page
    if per_page is None:
        per_page = default_per_page
    per_page = max(1, min(per_page, max_per_page))
    return page, per_page


# Error handler helpers (to register in create_app if desired)


def handle_http_exception(e):
    """
    Handler para HTTPException.

    - Si la petición parece dirigida al API (ruta que empieza con /api o el cliente
      acepta JSON), devuelve un payload JSON consistente.
    - Si es una petición web (HTML), delega al handler HTML para renderizar la
      página de error.
    """
    code = e.code if hasattr(e, "code") else 500
    message = e.description if hasattr(e, "description") else str(e)

    wants_json = (
        request.path.startswith("/api")
        or request.accept_mimetypes.accept_json
        or request.is_json
    )

    if not wants_json:
        # Delegar a handlers HTML para rutas web
        if code == 404:
            return web_error.not_found(e)
        if code == 401:
            return web_error.Unauthorized_error(e)
        return web_error.internal_error(e)

    # Normalizar código de error legible para máquinas
    code_map = {
        400: "invalid_data",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        415: "unsupported_media_type",
    }
    err_code = code_map.get(code, "error")
    return {"error": {"code": err_code, "message": message}}, code


def handle_generic_exception(e):
    # Log the exception server-side (avoid exposing internals to clients)
    try:
        # Flask's logger (app.logger) may not be available here; use print as fallback
        import logging

        logging.exception(e)
    except Exception:
        pass

    wants_json = (
        request.path.startswith("/api")
        or request.accept_mimetypes.accept_json
        or request.is_json
    )

    if not wants_json:
        return web_error.internal_error(e)

    return {
        "error": {"code": "server_error", "message": "Unexpected server error"}
    }, 500


# Marshmallow validation error handler
def handle_validation_error(e):
    """
    Marshmallow ValidationError handler. Devuelve JSON uniforme con detalles.
    """
    wants_json = (
        request.path.startswith("/api")
        or request.accept_mimetypes.accept_json
        or request.is_json
    )

    if not wants_json:
        # Para peticiones web, renderizamos la página de error genérica
        return web_error.internal_error(e)

    return {
        "error": {
            "code": "invalid_data",
            "message": "Invalid input data",
            "details": e.messages,
        }
    }, 400


def _is_safe_next(next_url: str) -> bool:
    try:
        if not next_url:
            return False
        # Debe ser ruta relativa y empezar con '/'
        if not next_url.startswith("/"):
            return False
        # Evitar intentos de URL absolutas o esquema
        if "://" in next_url or next_url.startswith("//"):
            return False
        return True
    except Exception:
        return False
