from flask import Blueprint
from flask import render_template
from flask import flash
from flask import request
from flask import redirect
from flask import url_for
from flask import session
from src.core.tags import services as tags_services
from src.web.handlers.permissions import permiso_requerido

tags_bp = Blueprint("tags", __name__, template_folder="../../templates")


@tags_bp.route("/tags", methods=["GET"])
@permiso_requerido("tags_index")
def tags():
    # Obtener parámetros de la URL (se validan en el service)
    page = request.args.get("page", "1")
    per_page = request.args.get("per_page", "10")
    nombre = request.args.get("nombre", "")
    sort = request.args.get("sort", "nombre")  # Por defecto ordenar por nombre
    order = request.args.get("order", "asc")   # Por defecto ascendente

    tags, total, page_validated, per_page_validated = (
        tags_services.search_tags_with_pagination(
            nombre=nombre, page=page, per_page=per_page, sort=sort, order=order
        )
    )

    # Calcular total de páginas
    total_pages = (total + per_page_validated - 1) // per_page_validated

    return render_template(
        "tags/tags.html",
        tags=tags,
        page=page_validated,
        per_page=per_page_validated,
        total_pages=total_pages,
        total=total,
        nombre=nombre,
        sort=sort,
        order=order,
    )


@tags_bp.route("/crear", methods=["GET", "POST"])
@permiso_requerido("tags_new")
def crear_tag():
    if request.method == "POST":

        nombreNew = request.form.get("nombre", "").strip()

        # Validar nombre
        if not nombreNew:
            flash("El nombre del tag es obligatorio.", "danger")
            return render_template("tags/tags.html", tags=tags_services.search_tags())

        try:
            ok, msg, tag = tags_services.create_tag(nombreNew)
            if ok:
                flash("Tag creado correctamente.", "success")
            else:
                flash(msg, "danger")
        except Exception as e:
            flash(f"Error al crear tag: {str(e)}", "danger")
            # lleva al listado por creacion exitosa
        return redirect(url_for("tags.tags"))
    # GET
    return render_template("tags/create.html")


@tags_bp.route("/modificar", methods=["GET", "POST"])
@permiso_requerido("tags_update")
def modificar_tag():
    if request.method == "POST":
        # Extraer datos del formulario
        tag_id = request.form.get("tag_id", "").strip()
        new_nombre = request.form.get("nombre", "").strip()

        # Validar datos
        if not tag_id:
            flash("Error: no se especificó el tag a actualizar.", "danger")
            return redirect(url_for("tags.tags"))

        if not new_nombre:
            flash("El nombre del tag es obligatorio.", "danger")
            return redirect(url_for("tags.tags"))

        # Intentar actualizar el tag
        try:
            ok, msg, tag = tags_services.update_tag(tag_id, new_nombre)
            if ok:
                flash("Tag actualizado correctamente.", "success")
            else:
                flash(msg, "danger")
        except Exception as e:
            flash(f"Error al actualizar tag: {str(e)}", "danger")

        return redirect(url_for("tags.tags"))
    else:
        # GET: mostrar formulario de edición
        tag_id = request.args.get("tag_id")
        if not tag_id:
            flash("No se especificó el tag a editar.", "danger")
            return redirect(url_for("tags.tags"))

        # Buscar el tag por ID
        tag = tags_services.get_tag_by_id(tag_id)
        if not tag:
            flash("Tag no encontrado.", "danger")
            return redirect(url_for("tags.tags"))

        return render_template("tags/edit.html", tag=tag)


@tags_bp.route("/eliminar", methods=["POST"])
@permiso_requerido("tags_destroy")
def eliminar_tag():
    tag_id = request.args.get("tag_id", "").strip()

    if not tag_id:
        flash("No se especificó el tag a eliminar.", "danger")
        return redirect(url_for("tags.tags"))

    try:
        ok, msg = tags_services.delete_tag(tag_id)
        flash(msg, "success" if ok else "danger")
    except Exception as e:
        flash(f"Error al eliminar tag: {str(e)}", "danger")

    return redirect(url_for("tags.tags"))
