from datetime import datetime, timezone, timedelta
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base
from typing import List
from src.core.utils.datetime import argentina_datetime


class Usuario(Base):
    __tablename__ = "usuarios"
    from src.core.usuario_tiene_sitios_favoritos.models import UsuarioTieneSitioFavorito

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = Column(String(255), unique=True, nullable=False)
    nombre: Mapped[str] = Column(String(100), nullable=False)
    apellido: Mapped[str] = Column(String(100), nullable=False)
    password: Mapped[str] = Column(String(255), nullable=False)
    activo: Mapped[bool] = Column(Boolean, nullable=False, default=True)
    rol = Column(ForeignKey("rol.nombre"))
    created_at: Mapped[datetime] = Column(
        DateTime, nullable=False, default=argentina_datetime
    )
    eliminado: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    system_admin: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    bloqueado: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    sitios_favoritos = relationship(
        "UsuarioTieneSitioFavorito", back_populates="usuario"
    )

    def __repr__(self) -> str:
        return f"<Usuario(id={self.id}, email={self.email}, nombre={self.nombre}, apellido={self.apellido}, rol={self.rol}, activo={self.activo})>"
