from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from src.web.handlers.system_admin import system_admin_required
from src.core import feature_flags as feature_flags_core
from src.core import usuarios as usuarios_core

feature_flags_bp = Blueprint("feature_flags", __name__, url_prefix="/feature_flags")


def validate_mensaje(mensaje):
    """Valida el mensaje para los flags."""
    if mensaje.strip() == "":
        flash("Debe proporcionar un mensaje.", "error")
        return False
    if len(mensaje) > 50:
        flash("El mensaje no puede exceder los 50 caracteres.", "error")
        return False
    return True


@feature_flags_bp.route("/panel", methods=["GET", "POST"])
@system_admin_required
def panel_flags():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        estado = request.form.get("estado") == "on"
        mensaje = request.form.get("mensaje", "")
        usuario = session.get("user", "system")

        if nombre == "admin_maintenance_mode" and estado == True:
            if not validate_mensaje(mensaje):
                return redirect(url_for("feature_flags.panel_flags"))
        if nombre == "portal_maintenance_mode" and estado == True:
            if not validate_mensaje(mensaje):
                return redirect(url_for("feature_flags.panel_flags"))

        feature_flags_core.update_flag(nombre, estado, mensaje, usuario)

        return redirect(url_for("feature_flags.panel_flags"))

    user = session.get("user")
    flags = feature_flags_core.get_all_flags()
    return render_template("feature_flags/panel.html", flags=flags, usuario=user)


@feature_flags_bp.route("/portal_mantenimiento", methods=["GET", "POST"])
def portal_mantenimiento():
    """Página de mantenimiento para usuarios públicos."""
    flag = feature_flags_core.get_flag("portal_maintenance_mode")
    mensaje = flag.mensaje
    return render_template("portal_mantenimiento.html", mensaje=mensaje)
