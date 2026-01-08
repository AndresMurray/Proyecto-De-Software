from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, relationship
from src.core.rol_tiene_permisos.models import Rol_tiene_permiso
from src.core.database import Base


class Rol(Base):
    __tablename__ = "rol"

    nombre: Mapped[str] = Column(String(50), primary_key=True, nullable=False)
    created_at: Mapped[datetime] = Column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    # atributo que representa la relación desde Rol a la tabla intermedia
    rol_tiene_permisos = relationship("Rol_tiene_permiso", back_populates="rol")

    def __repr__(self):
        return f"<Rol( nombre='{self.nombre}', created_at='{self.created_at}')>"
