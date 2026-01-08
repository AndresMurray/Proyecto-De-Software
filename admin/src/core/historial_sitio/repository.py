from src.core.historial_sitio.models import HistorialSitio
from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db

# from src.core.usuarios.models import Usuario
# from src.core.roles.models import Rol
# from src.core.rol_tiene_permisos.models import Rol_tiene_permiso
# from src.core.rol_permisos.models import Rol_permiso
from sqlalchemy.orm import selectinload


def create_historial_sitio(
    historialSitio: HistorialSitio,
) -> tuple[bool, str, HistorialSitio | None]:
    """Crea un historial de sitio en la base de datos.
    Retorna una tupla (exito: bool, mensaje: str, historialSitio: Optional[HistorialSitio])
    """
    try:
        db.session.add(historialSitio)
        db.session.commit()
        db.session.refresh(historialSitio)
        return True, "Historial de sitio creado con éxito.", historialSitio
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def get_historiales_del_sitio_ordenados(id_sitio: int) -> List[HistorialSitio]:
    """Obtiene todos los historiales de un sitio histórico específico.
    Retorna una lista de objetos HistorialSitio.
    """
    return (
        db.session.query(HistorialSitio)
        .filter(HistorialSitio.id_sitio == id_sitio)
        .options(selectinload(HistorialSitio.usuario))
        .order_by(HistorialSitio.made_at.desc())
        .all()
    )
