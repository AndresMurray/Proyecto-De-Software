from flask import flash
from src.core.feature_flags import repository
from src.core.feature_flags.models import FeatureFlag


def active_maintenance_mode(mensaje: str):
    return repository.activate_maintenance_mode(mensaje)


def deactivate_maintenance_mode():
    """Desactiva el modo de mantenimiento si está activo."""
    return repository.deactivate_maintenance_mode()


def active_portal_maintenance_mode(mensaje: str):
    return repository.activate_portal_maintenance_mode(mensaje)


def deactivate_portal_maintenance_mode():
    """Desactiva el modo de mantenimiento del portal si está activo."""
    return repository.deactivate_portal_maintenance_mode()


def active_reviews_enabled():
    return repository.activate_reviews_enabled()


def deactivate_reviews_enabled():
    """Desactiva el modo de mantenimiento del portal si está activo."""
    return repository.deactivate_reviews_enabled()


def get_all_flags():
    return repository.get_all_flags()


def get_flag(nombre: str):
    return repository.get_flag(nombre)


def update_flag(nombre: str, estado: bool, mensaje: str, usuario: str):
    feature_flag = repository.get_flag(nombre)
    if feature_flag.estado == estado:
        return False  # No hay cambios, no se actualiza
    else:
        if estado == True:
            # preguntar por los diferentes flags
            if nombre == "admin_maintenance_mode":
                active_maintenance_mode(mensaje)
                flash("Modo de mantenimiento activado.", "success")
            if nombre == "portal_maintenance_mode":
                active_portal_maintenance_mode(mensaje)
                flash("Modo de mantenimiento de portal activado.", "success")
            if nombre == "reviews_enabled":
                active_reviews_enabled()
                flash("Reseñas habilitadas.", "success")
        else:
            # preguntar por los diferentes flags
            if nombre == "admin_maintenance_mode":
                deactivate_maintenance_mode()
                flash("Modo de mantenimiento desactivado.", "success")
            if nombre == "portal_maintenance_mode":
                deactivate_portal_maintenance_mode()
                flash("Modo de mantenimiento de portal desactivado.", "success")
            if nombre == "reviews_enabled":
                deactivate_reviews_enabled()
                flash("Reseñas deshabilitadas.", "success")


def getMessage():
    return repository.getMessage()
