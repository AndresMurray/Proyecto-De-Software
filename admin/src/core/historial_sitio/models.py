from datetime import datetime, timezone, timedelta
from enum import Enum
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


def argentina_datetime() -> datetime:
    """Devuelve la fecha y hora actual en la zona horaria de Argentina (UTC-3)."""
    return datetime.now(timezone(timedelta(hours=-3)))


class HistorialSitio(Base):
    __tablename__ = "historial_sitio"
    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    id_sitio: Mapped[int] = Column(ForeignKey("sitios_historicos.id"), nullable=False)
    id_usuario: Mapped[int] = Column(ForeignKey("usuarios.id"), nullable=False)
    made_at: Mapped[datetime] = Column(
        DateTime, nullable=False, default=argentina_datetime
    )
    sitio = relationship("SitioHistorico", back_populates="historiales")
    usuario = relationship("Usuario")

    tipo_de_accion: Mapped[int] = Column(String(50), nullable=False)

    def __repr__(self) -> str:
        return f"<HistorialSitio(id={self.id}, id_usuario={self.id_usuario}, made_at={self.made_at}, tipo_de_accion={self.tipo_de_accion})>"
