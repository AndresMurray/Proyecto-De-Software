from src.core.feature_flags.models import FeatureFlag
from src.core.database import db
from datetime import datetime, timezone, timedelta
from typing import Optional
from flask import session


def argentina_datetime() -> datetime:
    return datetime.now(timezone(timedelta(hours=-3)))


def get_all_flags():
    return db.session.query(FeatureFlag).order_by(FeatureFlag.nombre).all()


def get_flag(nombre: str) -> Optional[FeatureFlag]:
    return db.session.query(FeatureFlag).filter_by(nombre=nombre).first()


def update_flag(nombre: str, estado: bool, mensaje: str, usuario: str):
    flag = get_flag(nombre)
    if flag:
        flag.estado = estado
        flag.mensaje = mensaje
        flag.usuario_modificacion = usuario
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


def activate_maintenance_mode(mensaje: str):
    flag = get_flag("admin_maintenance_mode")
    if flag and not flag.estado:
        flag.estado = True
        flag.mensaje = mensaje
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


def deactivate_maintenance_mode():
    flag = get_flag("admin_maintenance_mode")
    if flag and flag.estado:
        flag.mensaje = ""
        flag.estado = False
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


def getMessage():
    flag = get_flag("admin_maintenance_mode")
    if flag:
        return flag.mensaje
    return ""


""" activar portal de mantenimiento """


def activate_portal_maintenance_mode(mensaje: str):
    flag = get_flag("portal_maintenance_mode")
    if flag and not flag.estado:
        flag.estado = True
        flag.mensaje = mensaje
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


""" desactivar portal de mantenimiento """


def deactivate_portal_maintenance_mode():
    flag = get_flag("portal_maintenance_mode")
    if flag and flag.estado:
        flag.mensaje = ""
        flag.estado = False
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


""" activar reviews """


def activate_reviews_enabled():
    flag = get_flag("reviews_enabled")
    if flag and not flag.estado:
        flag.estado = True
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False


""" desactivar reviews """


def deactivate_reviews_enabled():
    flag = get_flag("reviews_enabled")
    if flag and flag.estado:
        flag.estado = False
        flag.usuario_modificacion = session.get("user")
        flag.fecha_modificacion = argentina_datetime()
        db.session.commit()
        return True
    return False
