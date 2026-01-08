from src.web.helpers.auth_helper import get_user_id
from src.core.sitios_historicos import services
from src.core.tags import services as tags_services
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
from src.web.handlers.flags import admin_maintenance_mode
from src.core import categorias as categoria
from src.core import imagen_sitio as imagen_sitio_core
from src.core import historial_sitio

sitios_bp = Blueprint("sitios", __name__)


def get_current_user_role():
    rol = (session.get("role") or "").strip().lower()
    return rol


@sitios_bp.route("/sitios/exportar_csv")
@admin_maintenance_mode()
@permiso_requerido("sites_export")
def exportar_csv():
    """
    Exporta sitios históricos a formato CSV.
    """
    filtros = services.procesar_filtros_request_service(request.args)

    # Delegar la lógica al servicio
    ok, mensaje, contenido_csv = services.exportar_csv_service(filtros)

    if not ok:
        flash(mensaje, "warning" if "No hay datos" in mensaje else "danger")
        return redirect(url_for("sitios.listar_sitios"))

    # Generar respuesta HTTP
    now = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"sitios_filtrados_{now}.csv"

    response = Response(contenido_csv, mimetype="text/csv; charset=utf-8")
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response


@sitios_bp.route("/sitios")
@admin_maintenance_mode()
@permiso_requerido("sites_index")
def listar_sitios():
    """
    Lista los sitios históricos con filtros y paginación.
    """
    page = int(request.args.get("pagina", 1))
    filtros = services.procesar_filtros_request_service(request.args)

    # Delegar la lógica al servicio
    template_data = services.listar_sitios_completo_service(filtros, page)

    # Agregar parámetros específicos del controlador
    template_data["confirm_delete"] = request.args.get("confirm_delete")

    return render_template("sitios/listar.html", **template_data)


@sitios_bp.route("/sitios/nuevo", methods=["GET", "POST"])
@admin_maintenance_mode()
@permiso_requerido("sites_new")
def crear_sitio():
    """Crea un nuevo sitio histórico."""
    if request.method == "POST":
        # Obtener imágenes del formulario
        imagenes = request.files.getlist('imagenes')
        
        # Construir lista de diccionarios con metadata para cada imagen SOLO si hay imágenes
        imagenes_con_metadata = []
        
        if imagenes and imagenes[0].filename != '':
            print("=" * 60)
            print("🔍 DEBUG - CONTROLADOR - IMÁGENES CON METADATA")
            print(f"Total imágenes recibidas: {len(imagenes)}")
            
            for idx, img in enumerate(imagenes):
                # Obtener metadata de cada imagen desde el formulario
                titulo = request.form.get(f'imagen_titulo_{idx}', '').strip()
                descripcion = request.form.get(f'imagen_descripcion_{idx}', '').strip()
                es_portada = request.form.get(f'imagen_portada_{idx}') == 'on'
                
                imagen_data = {
                    'file': img,
                    'titulo': titulo,
                    'descripcion': descripcion if descripcion else None,
                    'es_portada': es_portada
                }
                
                imagenes_con_metadata.append(imagen_data)
        
        # Agregar imágenes con metadata al formulario
        datos_form = dict(request.form)
        datos_form['imagenes'] = imagenes_con_metadata
        
        # Delegar toda la lógica al servicio
        ok, mensaje, sitio = services.crear_sitio_completo_service(datos_form)
        
        if ok and sitio:
            flash("Sitio histórico creado correctamente.", "success")
            return redirect(url_for("sitios.listar_sitios"))
        else:
            flash(mensaje, "danger")
            categoria_lista = categoria.get_all_categories()
            tags = tags_services.search_tags()
            return render_template(
                "sitios/formulario.html",
                modo="crear",
                datos=request.form,
                categorias=categoria_lista,
                tags=tags,
            )

    categoria_lista = categoria.get_all_categories()
    tags = tags_services.search_tags()
    return render_template(
        "sitios/formulario.html", modo="crear", categorias=categoria_lista, tags=tags
    )


@sitios_bp.route("/sitios/<int:id>/editar", methods=["GET", "POST"])
@admin_maintenance_mode()
@permiso_requerido("sites_update")
def editar_sitio(id):
    sitio = services.get_sitio_service(id)
    if not sitio:
        flash("Sitio no encontrado.", "danger")
        return redirect(url_for("sitios.listar_sitios"))
    if request.method == "POST":
        # Obtener el sitio para editar
        sitio = services.get_sitio_service(id)
        if not sitio:
            flash("Sitio no encontrado.", "danger")
            return redirect(url_for("sitios.listar_sitios"))


        # Obtener imágenes del formulario si se subieron nuevas
        imagenes = request.files.getlist('imagenes')
        
        if imagenes and imagenes[0].filename != '':
            print("=" * 60)
            print("🔍 DEBUG - CONTROLADOR EDITAR - IMÁGENES CON METADATA")
            print(f"Total imágenes recibidas: {len(imagenes)}")
            
            # Construir lista de diccionarios con metadata para cada imagen
            imagenes_con_metadata = []
            for idx, img in enumerate(imagenes):
                # Obtener metadata de cada imagen desde el formulario
                titulo = request.form.get(f'imagen_titulo_{idx}', '').strip()
                descripcion = request.form.get(f'imagen_descripcion_{idx}', '').strip()
                es_portada = request.form.get(f'imagen_portada_{idx}') == 'on'
                
                imagen_data = {
                    'file': img,
                    'titulo': titulo,
                    'descripcion': descripcion if descripcion else None,
                    'es_portada': es_portada
                }
                
                imagenes_con_metadata.append(imagen_data)
            
            # Validar las nuevas imágenes
            ok, msg = imagen_sitio_core.validar_imagenes(imagenes_con_metadata)
            if not ok:
                flash(msg, "danger")
                ok, mensaje, sitio, categorias, tags, sitio_tags = (
                    services.obtener_sitio_para_edicion_service(id)
                )
                return render_template(
                    "sitios/formulario.html",
                    modo="editar",
                    sitio=sitio,
                    categorias=categorias,
                    tags=tags,
                    sitio_tags=sitio_tags,
                    datos=request.form
                )
            
            # Guardar las nuevas imágenes
            ok_guardar = services.guardar_imagenes(imagenes_con_metadata, id)
            
            if ok_guardar:
                historial_sitio.crear_historial_sitio(id, get_user_id(), "CAMBIO_DE_IMAGENES")
                flash("Imágenes agregadas correctamente.", "success")
            else:
                flash("No se pudieron agregar las imágenes", "warning")

        # Procesar cambio de portada si se seleccionó una
        nueva_portada_id = request.form.get('cambiar_portada')
        if nueva_portada_id:
            ok_portada = imagen_sitio_core.cambiar_portada_sitio(id, int(nueva_portada_id))
            if ok_portada:
                flash("Portada actualizada correctamente.", "success")
                return render_template(
                "sitios/formulario.html", modo="editar", datos=request.form, sitio=sitio
            )
            else:
                flash("No se pudo actualizar la portada.", "warning")

        # Delegar toda la lógica al servicio
        ok, mensaje = services.editar_sitio_completo_service(sitio, dict(request.form))

        if ok:
            flash("Sitio histórico actualizado.", "success")
            return redirect(url_for("sitios.listar_sitios"))
        else:
            flash(msg, "danger")
            return render_template("sitios/formulario.html", modo="editar", datos=datos, sitio=sitio)
    categorias = categoria.get_all_categories()
    tags = tags_services.search_tags()
    # Obtener tags asociados al sitio para inicializar en el formulario
    sitio_tags = []
    if hasattr(sitio, 'sitio_compuesto_por_tag'):
        for sct in sitio.sitio_compuesto_por_tag:
            if hasattr(sct, 'tag') and sct.tag:
                sitio_tags.append(sct.tag)
    
    return render_template("sitios/formulario.html", modo="editar", sitio=sitio, categorias=categorias, tags=tags, sitio_tags=sitio_tags)



@sitios_bp.route("/sitios/<int:id>/eliminar", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("sites_destroy")
def eliminar_sitio(id):
    """Elimina un sitio histórico tras confirmación."""
    confirmado = request.form.get("confirm") == "1"

    # Delegar la lógica al servicio
    ok, mensaje, redirect_param = services.eliminar_sitio_completo_service(
        id, confirmado
    )

    if not ok:
        flash(mensaje, "danger")
    elif redirect_param:
        # Requiere confirmación
        return redirect(url_for("sitios.listar_sitios") + "?" + redirect_param)
    else:
        flash(mensaje, "success")

    return redirect(url_for("sitios.listar_sitios"))


@sitios_bp.route("/sitios/<int:sitio_id>/imagenes/<int:imagen_id>/eliminar", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("sites_update")
def eliminar_imagen(sitio_id, imagen_id):
    """Elimina una imagen de un sitio histórico."""
    
    
    # Obtener la imagen para validar si es portada
    imagen = imagen_sitio_core.get_imagen_by_id(imagen_id)
    
    # Eliminar la imagen
    ok, msg= imagen_sitio_core.delete_imagen_sitio(imagen)
    if ok: 
        historial_sitio.crear_historial_sitio(sitio_id, get_user_id(), "CAMBIO_DE_IMAGENES")
    flash(msg, "success" if ok else "danger")

    return redirect(url_for("sitios.editar_sitio", id=sitio_id))


@sitios_bp.route("/sitios/<int:sitio_id>/imagenes/ordenar", methods=["POST"])
@admin_maintenance_mode()
@permiso_requerido("sites_update")
def ordenar_imagenes(sitio_id):
    """Actualiza el orden de las imágenes de un sitio histórico."""
    
    # Obtener el diccionario de órdenes desde el formulario
    # Formato esperado: imagen_orden_<id> = nuevo_orden
    ordenes = {}
    for key in request.form.keys():
        if key.startswith('imagen_orden_'):
            imagen_id = key.replace('imagen_orden_', '')
            nuevo_orden = request.form.get(key)
            ordenes[imagen_id] = nuevo_orden
    
    if ordenes:
        ok, msg = imagen_sitio_core.actualizar_orden_imagenes(ordenes)
        flash(msg, "success" if ok else "danger")
    else:
        flash("No se recibieron cambios de orden", "warning")
    
    return redirect(url_for("sitios.editar_sitio", id=sitio_id))



@sitios_bp.route("/sitios/<int:id>")
@admin_maintenance_mode()
@permiso_requerido("sites_show")
def ver_sitio(id):
    """Muestra el detalle de un sitio histórico."""
    # Delegar la lógica al servicio
    ok, mensaje, sitio, tags = services.obtener_sitio_para_detalle_service(id)

    if not ok:
        flash(mensaje, "danger")
        return redirect(url_for("sitios.listar_sitios"))

    return render_template("sitios/detalle.html", sitio=sitio, tags=tags)

