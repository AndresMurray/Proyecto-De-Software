from flask import Blueprint, render_template, request, redirect, url_for, flash
import re
from datetime import datetime
from src.core import usuarios as usuarios_core
from src.web.handlers.permissions import (
    permiso_requerido,
)  # Al usarlo usarlo por debajo del blueprint
from src.core.historial_sitio import (
    buscar_historiales_sitio,
    validar_parametros,
    paginar_historiales_sitio,
)
from src.core.sitios_historicos import get_sitio_service

historiales_sitios_bp = Blueprint("historiales", __name__)


@historiales_sitios_bp.route("/historiales/<int:id_sitio>")
@permiso_requerido("sites_history")
def listar_historiales_sitio(id_sitio: int):
    tipo_de_accion = request.args.get("tipo_de_accion") or None
    usuario = request.args.get("usuario") or None
    fecha_desde_str = request.args.get("fecha_desde") or None
    fecha_hasta_str = request.args.get("fecha_hasta") or None
    page = request.args.get("page", 1, type=int)
    per_page = 25

    # Convertir strings de fecha a objetos datetime
    fecha_desde = None
    fecha_hasta = None

    if fecha_desde_str:
        try:
            fecha_desde = datetime.strptime(fecha_desde_str, "%Y-%m-%d")
        except ValueError:
            flash("Formato de fecha desde inválido", "error")

    if fecha_hasta_str:
        try:
            fecha_hasta = datetime.strptime(fecha_hasta_str, "%Y-%m-%d")
            # Agregar 23:59:59 para incluir todo el día
            fecha_hasta = fecha_hasta.replace(hour=23, minute=59, second=59)
        except ValueError:
            flash("Formato de fecha hasta inválido", "error")

    (valido, mensaje) = validar_parametros(tipo_de_accion, fecha_desde, fecha_hasta)
    if not valido:
        flash(mensaje, "error")
        return redirect(
            url_for("historiales.listar_historiales_sitio", id_sitio=id_sitio)
        )

    historiales_filtrados = buscar_historiales_sitio(
        id_sitio,
        mail_usuario=usuario,
        tipo_de_accion=tipo_de_accion,
        fecha_y_hora_argentina_desde=fecha_desde,
        fechay_hora_argentina_hasta=fecha_hasta,
    )

    # Aplicar paginación
    historiales_paginados = paginar_historiales_sitio(
        historiales_filtrados, page=page, per_page=per_page
    )

    nombre_sitio = get_sitio_service(id_sitio).nombre
    total_pages = (
        (len(historiales_filtrados) + per_page - 1) // per_page
        if len(historiales_filtrados) > 0
        else 1
    )

    return render_template(
        "historiales_sitio.html",
        id_sitio=id_sitio,
        historiales=historiales_paginados,
        page=page,
        total_pages=total_pages,
        nombre_sitio=nombre_sitio,
    )
