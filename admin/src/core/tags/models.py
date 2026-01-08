from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


class Tag(Base):
    __tablename__ = "tag"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = Column(String(255), unique=True, nullable=False)
    slug: Mapped[str] = Column(String(100), nullable=False, unique=True)
    created_at: Mapped[datetime] = Column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    sitio_compuesto_por_tag = relationship(
        "Sitio_compuesto_por_tag", back_populates="tag"
    )

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, nombre={self.nombre}, slug={self.slug}, created_at={self.created_at})>"
