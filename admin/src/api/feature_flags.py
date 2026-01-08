from flask_restful import Resource
from src.core import feature_flags as feature_flags_core


class PortalMaintenanceModeResource(Resource):
    """API endpoint para verificar si el portal está en modo mantenimiento."""

    def get(self):
        flag = feature_flags_core.get_flag("portal_maintenance_mode")
        
        return {
            "estado": flag.estado if flag else False,
            "mensaje": flag.mensaje if flag and flag.mensaje else "El portal se encuentra en mantenimiento."
        }, 200


class ReviewsEnabledResource(Resource):
    """API endpoint para verificar si las reseñas están habilitadas."""

    def get(self):
        flag = feature_flags_core.get_flag("reviews_enabled")
        
        return {
            "estado": flag.estado if flag else True,
        }, 200
