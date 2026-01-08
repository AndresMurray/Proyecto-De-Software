from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.EstadoResenia import EstadoResenia
from src.core.database import Base


class Reseña(Base):
    __tablename__ = "reseñas"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    descripcion: Mapped[str] = Column(String(255), nullable=False)
    created_at: Mapped[datetime] = Column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    id_persona = Column(ForeignKey("usuarios.id"), nullable=False)
    id_sitio = Column(ForeignKey("sitios_historicos.id"), nullable=False)
    aprobada = Column(Boolean, nullable=False, default=False)
    borrado = Column(Boolean, nullable=False, default=False)
    motivo = Column(String(255), nullable=True)
    puntuacion = Column(Integer, nullable=False, default=1)
    estado = Column(String(50), nullable=False, default=EstadoResenia.PENDIENTE.value)

    # Relación con Usuario
    persona = relationship("Usuario", foreign_keys=[id_persona])

    def __repr__(self) -> str:
        return f"<Reseña(id={self.id}, descripcion={self.descripcion}, id_persona={self.id_persona}, id_sitio={self.id_sitio}, estado={self.estado},puntuacion={self.puntuacion})>"
