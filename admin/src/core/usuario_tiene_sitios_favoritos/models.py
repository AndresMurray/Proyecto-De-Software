from sqlalchemy import Column, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from src.core.database import Base


class UsuarioTieneSitioFavorito(Base):
    __tablename__ = "usuario_tiene_sitio_favorito"
    usuario_id: Mapped[int] = Column(ForeignKey("usuarios.id"), primary_key=True)
    sitio_id: Mapped[int] = Column(ForeignKey("sitios_historicos.id"), primary_key=True)
    usuario = relationship("Usuario", back_populates="sitios_favoritos")
    sitio = relationship("SitioHistorico", back_populates="usuarios_favoritos")

    def __repr__(self) -> str:
        return f"<UsuarioTieneSitioFavorito(usuario_id={self.usuario_id}, sitio_id={self.sitio_id})>"
