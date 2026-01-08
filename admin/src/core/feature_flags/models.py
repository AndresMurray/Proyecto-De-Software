from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer
from sqlalchemy.orm import Mapped
from src.core.database import Base


class FeatureFlag(Base):
    __tablename__ = "feature_flags"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = Column(String(50), unique=True, nullable=False)
    descripcion: Mapped[str] = Column(String(255), nullable=False)
    estado: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    mensaje: Mapped[str] = Column(String(255), nullable=True)
    usuario_modificacion: Mapped[str] = Column(String(100), nullable=False)
    fecha_modificacion: Mapped[datetime] = Column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    def __repr__(self):
        return f"<FeatureFlag(nombre={self.nombre}, estado={self.estado})>"
