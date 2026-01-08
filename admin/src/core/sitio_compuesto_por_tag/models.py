from sqlalchemy import Column, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


class Sitio_compuesto_por_tag(Base):
    __tablename__ = "sitio_compuesto_por_tag"
    tag_id: Mapped[int] = Column(ForeignKey("tag.id"), primary_key=True)
    sitio_id: Mapped[int] = Column(ForeignKey("sitios_historicos.id"), primary_key=True)
    tag = relationship("Tag", back_populates="sitio_compuesto_por_tag")
    sitios_historicos = relationship(
        "SitioHistorico", back_populates="sitio_compuesto_por_tag"
    )

    def __repr__(self) -> str:
        return (
            f"<Sitio_compuesto_por_tag(sitio_id={self.sitio_id} tag_id={self.tag_id})>"
        )
