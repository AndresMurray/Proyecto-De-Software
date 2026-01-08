from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


class Rol_permiso(Base):
    __tablename__ = "rol_permiso"
    nombre: Mapped[str] = Column(String(100), primary_key=True, nullable=False)
    created_at: Mapped[datetime] = Column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    eliminado: Mapped[bool] = Column(Boolean, nullable=False, default=False)

    # atributo que representa la relación desde Permiso a la tabla intermedia
    rol_tiene_permisos = relationship("Rol_tiene_permiso", back_populates="permiso")

    def __repr__(self) -> str:
        return f"<Rol_Permiso(nombre={self.nombre} eliminado={self.eliminado}) created_at={self.created_at}>"
