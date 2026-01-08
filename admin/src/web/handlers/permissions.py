from functools import wraps
from flask import session, redirect, url_for, flash
from src.web.helpers.auth_helper import (
    is_authenticated,
    has_role,
    has_permission,
    is_system_admin,
)


def permiso_requerido(nombre_permiso):
    """Verifica si el usuario tiene sesión iniciada, y si la tiene
    verifica si posee permisos para acceder a la page"""

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not is_authenticated():
                flash("Debes iniciar sesión", "error")
                return redirect(url_for("auth.login"))  # ruta de login
            if not is_system_admin() and nombre_permiso not in session.get(
                "permisos", []
            ):
                flash("No tienes permiso para acceder a esta página", "error")
                return redirect(url_for("home.home"))  # ruta de home o página de error
            return f(*args, **kwargs)

        return decorated_function

    return decorator
