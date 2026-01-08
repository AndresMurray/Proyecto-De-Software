from src.core import feature_flags as feature_flags_core
from functools import wraps
from flask import session, redirect, url_for, flash, render_template


def admin_maintenance_mode():
    """
    Verifica si el sistema está en modo de mantenimiento admin. Bloquea acceso si está en mantenimiento, excepto para system admins.
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            flag = feature_flags_core.get_flag("admin_maintenance_mode")
            if flag and flag.estado == True:
                # Verificar si es system admin

                msg = feature_flags_core.getMessage()
                if session.get("system_admin", False):
                    # Permitir acceso a system admin pero mostrar advertencia
                    flash(msg, "warning")
                    return redirect(
                        url_for("feature_flags.panel_flags")
                    )  # Continuar con la función original

                # Para usuarios normales, bloquear acceso
                session.clear()
                flash(msg, "error")
                return redirect(
                    url_for("auth.login")
                )  # Redirigir a portal mantenimiento

            # IMPORTANTE: Si NO está en mantenimiento, ejecutar la función original
            return f(*args, **kwargs)

        return decorated_function

    return decorator


def portal_maintenance_mode():
    """
    Verifica si el sistema está en modo de mantenimiento del portal. Bloquea acceso si está en mantenimiento, excepto para system admins.
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            flag = feature_flags_core.get_flag("portal_maintenance_mode")
            if flag and flag.estado == True:
                # Verificar si es system admin
                user = session.get("user", {})
                msg = feature_flags_core.getMessage()
                if isinstance(user, dict) and user.get("system_admin", False):
                    # Permitir acceso a system admin pero mostrar advertencia
                    flash(msg, "warning")
                    return f(*args, **kwargs)  # Continuar con la función original

                # Para usuarios normales, bloquear acceso
                flash(msg, "error")
                return redirect(url_for("auth.login"))  # Redirigir a login
            return f(*args, **kwargs)

        return decorated_function

    return decorator


def reviews_enabled():
    """
    Verifica si el flag de reviews_enabled está activo. Si no lo está, bloquea acceso a la funcionalidad de reseñas.
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            flag = feature_flags_core.get_flag("reviews_enabled")
            if flag and not flag.estado:
                flash(
                    "La funcionalidad de reseñas está deshabilitada temporalmente.",
                    "error",
                )
                return redirect(
                    url_for("home.home")
                )  # Redirigir a home o a otra página adecuada
            return f(*args, **kwargs)

        return decorated_function

    return decorator
