from src.core.reseñas import services
from src.core.sitios_historicos import services as sitio_services
from src.core.usuarios import services as usuario_services
from src.web.handlers.flags import admin_maintenance_mode
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response,
    session,
)
from src.web.handlers.permissions import permiso_requerido
from datetime import datetime

resenas_bp = Blueprint("reseñas", __name__)

@resenas_bp.route("/listar_reseñas", methods=["GET"])
@admin_maintenance_mode()
@permiso_requerido("review_index")
def listar_reseñas():
    """
    Lista las reseñas con filtros y paginación.
    """
    page = int(request.args.get("pagina", 1))
    filtros = services.procesar_filtros(request.args)
    template_data = services.prepararTemplate(filtros, page)
    return render_template("reseñas/listar.html", **template_data)

@resenas_bp.route("/detalle_reseña/<int:id_resena>", methods=["GET"])
@admin_maintenance_mode()
@permiso_requerido("review_show")
def detalle_reseña(id_resena):
    """
    Muestra los detalles de una reseña específica.
    """
    reseña = services.get_reseña_by_id(id_resena)
    if not reseña:
        flash("Reseña no encontrada", "error")
        return redirect(url_for("reseñas.listar_reseñas"))
    nombre_sitio = sitio_services.get_sitio_service(reseña.id_sitio).nombre
    if not nombre_sitio:
        flash("Sitio histórico asociado no encontrado", "error")
        return redirect(url_for("reseñas.listar_reseñas"))
    nombre_usuario = usuario_services.get_user(reseña.id_persona).email
    if not nombre_usuario:
        flash("Usuario asociado no encontrado", "error")
        return redirect(url_for("reseñas.listar_reseñas"))
    
    page = int(request.args.get("pagina", 1))
    filtros = services.procesar_filtros(request.args)
    template_data = services.prepararTemplate(filtros, page)

    # Construir return_url conservando todos los query params recibidos
    return_url = url_for("reseñas.listar_reseñas", **request.args.to_dict(flat=True)) if request.args else url_for("reseñas.listar_reseñas")
    return render_template(
        "reseñas/detalle_reseña.html",
        reseña=reseña,
        nombre_sitio=nombre_sitio,
        nombre_usuario=nombre_usuario,
        return_url=return_url,
        **template_data
    )

@resenas_bp.route("/aprobar_reseña/<int:id_resena>", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("review_approve")
def aprobar_reseña(id_resena):
    """
    Aprueba una reseña específica.
    """
    ok, mensaje = services.aprobar_reseña(id_resena)
    flash(mensaje, "success" if ok else "error")
    return redirect(url_for("reseñas.detalle_reseña", id_resena=id_resena))

@resenas_bp.route("/rechazar_reseña/<int:id_resena>", methods=["POST"])
@admin_maintenance_mode() 
@permiso_requerido("review_reject")  
def rechazar_reseña(id_resena):
    """
    Rechaza una reseña específica.
    """
    motivo = request.form.get("motivo")
    ok, mensaje = services.rechazar_reseña(id_resena, motivo)
    flash(mensaje, "success" if ok else "error")
    return redirect(url_for("reseñas.detalle_reseña", id_resena=id_resena))

@resenas_bp.route("/eliminar_reseña/<int:id_resena>", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("review_destroy")
def eliminar_reseña(id_resena):
    """
    Elimina una reseña específica.
    """
    ok, mensaje = services.delete_reseña(id_resena) if hasattr(services, 'delete_reseña') else (False, "Función delete_reseña no implementada en services.")
    flash(mensaje, "success" if ok else "error")
    return redirect(url_for("reseñas.listar_reseñas"))
