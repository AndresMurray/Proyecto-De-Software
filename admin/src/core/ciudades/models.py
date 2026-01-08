from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped
from src.core.database import Base


class Ciudad(Base):
    __tablename__ = "ciudad"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = Column(String(100), nullable=False)
    nombre_provincia: Mapped[str] = Column(
        String(100), ForeignKey("provincia.nombre"), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Ciudad(id={self.id}, nombre={self.nombre})>"
