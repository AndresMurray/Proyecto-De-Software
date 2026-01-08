from typing import Tuple, List, Optional
from datetime import datetime
from .repository import create_historial_sitio, get_historiales_del_sitio_ordenados
from .models import HistorialSitio, argentina_datetime


def buscar_historiales_sitio(id_sitio: int, mail_usuario: Optional[str] = None, tipo_de_accion: Optional[str] = None, fecha_y_hora_argentina_desde: Optional[datetime] = None, fechay_hora_argentina_hasta: Optional[datetime] = None) -> List[HistorialSitio]:
    """ Busca historiales de un sitio histórico específico, con filtros opcionales."""
    historiales_del_sitio = get_historiales_del_sitio_ordenados(id_sitio)

    if mail_usuario:
        # Importar localmente para evitar importaciones circulares al cargar módulos
        from src.core.usuarios.services import get_by_email

        usuario = get_by_email(mail_usuario)
        historiales_del_sitio = [h for h in historiales_del_sitio if h.id_usuario == usuario.id] if usuario else []
    if (tipo_de_accion):
        historiales_del_sitio = [h for h in historiales_del_sitio if h.tipo_de_accion == tipo_de_accion]
    if (fecha_y_hora_argentina_desde and fechay_hora_argentina_hasta and fechay_hora_argentina_hasta > fecha_y_hora_argentina_desde):
        historiales_del_sitio = [h for h in historiales_del_sitio if fecha_y_hora_argentina_desde <= h.made_at <= fechay_hora_argentina_hasta]
    return historiales_del_sitio

def validar_parametros(tipo_de_accion: Optional[str], fecha_desde: Optional[datetime], fecha_hasta: Optional[datetime]) -> Tuple[bool, str]:
    """ Valida los parámetros de búsqueda de historiales de sitio. """
    if tipo_de_accion and tipo_de_accion not in ["EDICION", "ELIMINACION", "CREACION", "CAMBIO_DE_ESTADO", "CAMBIO_DE_TAGS", "CAMBIO_DE_IMAGENES"]:
        return False, "Tipo de acción inválido."
    if fecha_desde and fecha_hasta and fecha_hasta < fecha_desde:
        return False, "La fecha hasta no puede ser anterior a la fecha desde."
    return True, ""

def paginar_historiales_sitio(historiales: List[HistorialSitio], page: int, per_page: int) -> List[HistorialSitio]:
    """ Pagina los historiales de un sitio. """
    start = (page - 1) * per_page
    end = start + per_page
    return historiales[start:end]

def crear_historial_sitio(id_sitio: int, id_usuario:int, tipo_de_accion: str) -> Tuple[bool, str, Optional[HistorialSitio]]:
    """ Crea un nuevo historial de sitio. Retorna una tupla (exito: bool, mensaje: str, historialSitio: Optional[HistorialSitio]) """
    if tipo_de_accion not in ["EDICION", "ELIMINACION", "CREACION", "CAMBIO_DE_ESTADO", "CAMBIO_DE_TAGS", "CAMBIO_DE_IMAGENES"]:
        return False, "Tipo de acción inválido.", None
    nuevo_historial = HistorialSitio(
        id_sitio=id_sitio,
        id_usuario=id_usuario,
        made_at=argentina_datetime(),
        tipo_de_accion=tipo_de_accion
    )
    return create_historial_sitio(nuevo_historial)