from sqlalchemy import Column, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


class Rol_tiene_permiso(Base):
    __tablename__ = "rol_tiene_permiso"
    rol_id: Mapped[str] = Column(ForeignKey("rol.nombre"), primary_key=True)
    permiso_id: Mapped[str] = Column(ForeignKey("rol_permiso.nombre"), primary_key=True)
    rol = relationship("Rol", back_populates="rol_tiene_permisos")
    permiso = relationship("Rol_permiso", back_populates="rol_tiene_permisos")

    def __repr__(self) -> str:
        return (
            f"<Rol_tiene_Permiso(nombre_rol={self.rol_id} permiso={self.permiso_id})>"
        )
