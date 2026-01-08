from src.core.feature_flags.models import FeatureFlag
from src.core.database import db
from datetime import datetime


def run():
    flags = [
        {
            "nombre": "admin_maintenance_mode",
            "descripcion": "Modo mantenimiento de administración (bloquea el admin salvo login)",
            "estado": False,
            "mensaje": "",
            "usuario_modificacion": "system",
            "fecha_modificacion": datetime.utcnow(),
        },
        {
            "nombre": "portal_maintenance_mode",
            "descripcion": "Modo mantenimiento del portal público",
            "estado": False,
            "mensaje": "",
            "usuario_modificacion": "system",
            "fecha_modificacion": datetime.utcnow(),
        },
        {
            "nombre": "reviews_enabled",
            "descripcion": "Permitir nuevas reseñas en el portal",
            "estado": False,
            "mensaje": "",
            "usuario_modificacion": "system",
            "fecha_modificacion": datetime.utcnow(),
        },
    ]
    for flag in flags:
        if not db.session.query(FeatureFlag).filter_by(nombre=flag["nombre"]).first():
            db.session.add(FeatureFlag(**flag))
    db.session.commit()
