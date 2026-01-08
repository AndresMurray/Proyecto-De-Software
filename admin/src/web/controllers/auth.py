from flask import Blueprint
from flask import render_template
from flask import flash
from flask import request
from flask import redirect
from flask import url_for
from flask import session
from src.core import usuarios
from src.core import feature_flags as feature_flags_core
from src.web.handlers.permissions import permiso_requerido

auth_blueprint = Blueprint("auth", __name__, url_prefix="/auth")

DURATION_ACCESS_COOKIE = 2 * 60 * 60  # 2 hours in seconds

def _is_safe_next(next_url: str) -> bool:
    try:
        if not next_url:
            return False
        # Debe ser ruta relativa y empezar con '/'
        if not next_url.startswith('/'):
            return False
        # Evitar intentos de URL absolutas o esquema
        if '://' in next_url or next_url.startswith('//'):
            return False
        return True
    except Exception:
        return False
@auth_blueprint.get("/")
def login():
    if feature_flags_core.get_flag("admin_maintenance_mode").estado == True:
        msg = feature_flags_core.getMessage()
        flash(msg, "warning")
    return render_template("/usuarios/login.html")


@auth_blueprint.get("/perfil")
@permiso_requerido("user_show")
def perfil():
    return render_template(
        "/usuarios/perfil.html",
        usuario=usuarios.services.get_by_email(session.get("user")),
    )


@auth_blueprint.post("/authenticate")
def authenticate():
    params = request.form

    user, permisos, msg = usuarios.authenticate(
        email=params.get("email") or "", password=params.get("password") or ""
    )

    if not user:
        flash(msg, "error")
        return redirect(url_for("auth.login"))

    # obtiene el mensaje de mantenimiento si está activo
    if feature_flags_core.get_flag("admin_maintenance_mode").estado == True:
        msg = feature_flags_core.getMessage()

    if (
        feature_flags_core.get_flag("admin_maintenance_mode").estado == True
        and not user.system_admin
    ):
        flash(msg, "error")
        return redirect(url_for("feature_flags.portal_mantenimiento"))

    if (
        feature_flags_core.get_flag("admin_maintenance_mode").estado == True
        and user.system_admin
    ):
        flash(msg, "warning")

    session["user"] = user.email
    session["role"] = user.rol
    session["permisos"] = permisos
    session["id"] = user.id
    if user.system_admin:
        session["system_admin"] = True
    flash("La sesión se inició correctamente.", "success")
    return redirect(url_for("home.home"))


@auth_blueprint.get("/logout")
def logout():
    session.clear()
    flash("La sesión se cerró correctamente.", "info")

    return redirect(url_for("auth.login"))

