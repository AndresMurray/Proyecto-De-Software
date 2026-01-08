from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped
from src.core.database import Base


class Categoria(Base):
    __tablename__ = "categoria"

    nombre: Mapped[str] = Column(String(100), primary_key=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Categoria(nombre={self.nombre})>"
