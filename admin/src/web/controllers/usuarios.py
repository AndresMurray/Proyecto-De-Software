from flask import Blueprint, render_template, request, redirect, url_for, flash
import re
from src.core import usuarios as usuarios_core
from werkzeug.routing import BuildError
from src.web.handlers.permissions import (
    permiso_requerido,
)  # Al usarlo usarlo por debajo del blueprint
from src.web.handlers.flags import admin_maintenance_mode

usuarios_bp = Blueprint(
    "usuarios", __name__, template_folder="../../templates/usuarios"
)


@usuarios_bp.route("/crear", methods=["GET", "POST"])
@permiso_requerido("user_new")
@admin_maintenance_mode()
def crear_usuario():
    if request.method == "POST":
        data = {
            "email": request.form.get("email", ""),
            "nombre": request.form.get("nombre", ""),
            "apellido": request.form.get("apellido", ""),
            "password": request.form.get("password", ""),
            "activo": request.form.get("activo", "SI"),
            "rol": request.form.get("rol", "Usuario público"),
        }

        ok, user = usuarios_core.email_exists_eliminated(data["email"])
        if ok:
            ok = usuarios_core.reactivate_user(user, data)
            if ok:
                flash("Usuario reactivado correctamente.", "success")
                return redirect(url_for("usuarios.ver_usuarios"))

        ok, msg = usuarios_core.validate_fields(data, require_password=True)
        if not ok:
            flash(msg, "danger")
            return render_template("usuarios/create.html", form=data)

        ok_fmt, msg_fmt = usuarios_core._validate_format(data, require_password=True)
        if not ok_fmt:
            flash(msg_fmt, "danger")
            return render_template("usuarios/create.html", form=data)

        ok, msg, usuario = usuarios_core.create_user(data)
        if not ok:
            flash(msg, "danger")
            return render_template("usuarios/create.html", form=data)

        if ok and usuario is not None:
            # Redirigir al listado de usuarios tras creación exitosa
            return redirect(url_for("usuarios.ver_usuarios"))

    # GET
    return render_template("usuarios/create.html", form={})


@usuarios_bp.route("/<int:user_id>/eliminar", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("user_destroy")
def eliminar_usuario(user_id: int):

    # Restringir acceso solo a administradores falta agregar esto
    # Leer confirmación desde el form
    confirmed = request.form.get("confirm") == "1"
    user = usuarios_core.get_user(user_id)
    if not user:
        flash("Usuario no encontrado.", "warning")
        return redirect(url_for("usuarios.ver_usuarios"))
    if (getattr(user, "rol", "") or "").strip().lower() == "admin":
        flash("No se puede eliminar un usuario administrador.", "warning")
        return redirect(url_for("usuarios.ver_usuarios"))

    if not confirmed:
        # Redirigir al listado para renderizar confirmación desde la plantilla
        return redirect(url_for("usuarios.ver_usuarios", confirm_delete=user.id))

    ok = usuarios_core.delete_user(user_id)
    if ok:
        flash("Usuario eliminado correctamente.", "success")
    else:
        flash(
            "No se pudo eliminar el usuario (no existe o es administrador).", "warning"
        )
    return redirect(url_for("usuarios.ver_usuarios"))


@usuarios_bp.route("/", methods=["GET"])
@admin_maintenance_mode()
@permiso_requerido("user_index")
def ver_usuarios():
    email = request.args.get("email", "").strip()
    activo = request.args.get("activo", "")
    rol = request.args.get("rol", "").strip()
    sort = request.args.get("sort", "").strip()
    order = request.args.get("order", "asc").strip()

    # Convertir a enteros
    try:
        page = int(request.args.get("page", "1"))
    except ValueError:
        page = 1

    try:
        per_page = int(request.args.get("per_page", "25"))
    except ValueError:
        per_page = 25

    confirm_id = request.args.get("confirm_delete")

    users, total = usuarios_core.search_users(
        email, activo, rol, sort, order, page, per_page
    )

    confirm_user = None
    if confirm_id and str(confirm_id).isdigit():
        u = usuarios_core.get_user(int(confirm_id))
        if u and (getattr(u, "rol", "") or "").strip().lower() != "admin":
            confirm_user = u

    # calcular total de páginas
    total_pages = (total + per_page - 1) // per_page

    return render_template(
        "usuarios/listadoUsuarios.html",
        users=users,
        confirm_user=confirm_user,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
    )


@usuarios_bp.route("/editar/<int:user_id>", methods=["GET", "POST"])
@permiso_requerido("user_update")
@admin_maintenance_mode()
def editar_usuario(user_id):
    # Obtener el usuario
    usuario = usuarios_core.get_user(user_id)
    if usuario is None:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for("usuarios.ver_usuarios"))

    if request.method == "POST":
        # Procesar datos del formulario
        data = {
            "email": request.form.get("email", ""),
            "nombre": request.form.get("nombre", ""),
            "apellido": request.form.get("apellido", ""),
            "activo": request.form.get("activo", ""),
            "rol": request.form.get("rol", ""),
        }

        # Solo incluir password si se proporcionó uno nuevo
        if request.form.get("password"):
            data["password"] = request.form.get("password")

        # Validar datos
        ok, msg = usuarios_core.validate_fields(data, require_password=False)
        if not ok:
            flash(msg, "danger")
            return render_template("usuarios/edit.html", usuario=data)

        ok_fmt, msg_fmt = usuarios_core._validate_format(data, require_password=False)
        if not ok_fmt:
            flash(msg_fmt, "danger")
            return render_template("usuarios/edit.html", usuario=data)

        # Actualizar usuario
        ok, msg, updated_user = usuarios_core.edit_user(user_id, data)
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("usuarios.ver_usuarios"))
        else:
            return render_template("usuarios/edit.html", usuario=data)

    # GET - mostrar formulario con datos actuales
    usuario_data = {
        "email": usuario.email,
        "nombre": usuario.nombre,
        "apellido": usuario.apellido,
        "activo": usuario.activo,
        "rol": usuario.rol,
    }

    return render_template("usuarios/edit.html", usuario=usuario_data)


@usuarios_bp.route("/cambiar-rol", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("user_edit_permissions")
def cambiar_rol():
    user_id = request.form.get("user_id")
    nuevo_rol = request.form.get("rol", "").strip()
    if not user_id or not str(user_id).isdigit():
        flash("ID de usuario inválido.", "danger")
        return redirect(url_for("usuarios.ver_usuarios"))

    user_id = int(user_id)
    ok, msg, usr = usuarios_core.change_user_role(user_id, nuevo_rol)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("usuarios.ver_usuarios"))


@usuarios_bp.route("/bloquear/<int:user_id>", methods=["GET", "POST"])
@admin_maintenance_mode()
@permiso_requerido("user_blocked")
def bloquear_usuario(user_id):
    """Bloquear un usuario"""
    usuario = usuarios_core.get_user(user_id)
    if not usuario:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for("usuarios.ver_usuarios"))

    # Si es GET, mostrar confirmación
    if request.method == "GET":
        # Obtener los usuarios correctamente
        users_data, total = usuarios_core.search_users("", "", "", "", "asc", 1, 25)

        # Devuelve el mismo listado pero con confirm_block_user
        return render_template(
            "usuarios/listadoUsuarios.html",
            users=users_data,  # Aquí está la lista de usuarios
            confirm_block_user=usuario,
            page=1,
            per_page=25,
            total_pages=(total + 25 - 1) // 25,
        )

    # Si es POST, procesar la acción
    ok = usuarios_core.block_user(user_id)
    if ok:
        flash(f"Usuario {usuario.email} bloqueado correctamente.", "success")
    else:
        flash("Error al bloquear usuario.", "danger")

    return redirect(url_for("usuarios.ver_usuarios"))


@usuarios_bp.route("/desbloquear/<int:user_id>", methods=["GET", "POST"])
@admin_maintenance_mode()
@permiso_requerido("user_blocked")
def desbloquear_usuario(user_id):
    """Desbloquear un usuario"""
    usuario = usuarios_core.get_user(user_id)
    if not usuario:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for("usuarios.ver_usuarios"))

    # Si es una solicitud de confirmación (GET)
    if request.method == "GET":
        # Obtener los usuarios correctamente
        users_data, total = usuarios_core.search_users("", "", "", "", "asc", 1, 25)

        return render_template(
            "usuarios/listadoUsuarios.html",
            users=users_data,
            confirm_unblock_user=usuario,
            page=1,
            per_page=25,
            total_pages=(total + 25 - 1) // 25,
        )

    # Si es la confirmación (POST)
    if request.form.get("confirm") == "1":
        ok = usuarios_core.unblock_user(user_id)
        if ok:
            flash(f"Usuario {usuario.email} desbloqueado exitosamente.", "success")
        else:
            flash("Error al desbloquear usuario.", "danger")

    return redirect(url_for("usuarios.ver_usuarios"))
