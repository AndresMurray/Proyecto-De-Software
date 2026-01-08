from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped
from datetime import datetime
from src.core.database import Base


class Provincia(Base):
    __tablename__ = "provincia"
    nombre: Mapped[str] = Column(String(255), primary_key=True, autoincrement=False)

    def __repr__(self) -> str:
        return f"<Provincia(nombre={self.nombre})>"
