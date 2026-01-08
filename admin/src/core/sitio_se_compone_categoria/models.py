from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from src.core.database import Base


class SitioSeComponeCategoria(Base):
    __tablename__ = "sitio_se_compone_categoria"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sitio_id = Column(Integer, ForeignKey("sitios_historicos.id"), nullable=False)
    categoria_nombre = Column(
        String(100), ForeignKey("categoria.nombre"), nullable=False
    )

    sitio = relationship("SitioHistorico", back_populates="categorias_asociadas")
    categoria = relationship("Categoria")

    def __repr__(self):
        return f"SitioSeComponeCategoria(sitio_id={self.sitio_id}, categoria_nombre='{self.categoria_nombre}')"
