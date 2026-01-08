from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, relationship
from sqlalchemy import func
from src.core.database import Base
from geoalchemy2 import Geometry
from geoalchemy2.shape import to_shape
from sqlalchemy import ForeignKey
from src.core.imagen_sitio.models import ImagenSitio
from src.core.usuarios.models import argentina_datetime
from src.core.sitio_se_compone_categoria.models import SitioSeComponeCategoria
from src.core.usuario_tiene_sitios_favoritos.models import UsuarioTieneSitioFavorito
from sqlalchemy.orm import object_session
from src.core.reseñas.models import Reseña


class SitioHistorico(Base):
    __tablename__ = "sitios_historicos"
    

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = Column(String(100), nullable=False)
    descripcion_breve: Mapped[str] = Column(String(255), nullable=False)
    descripcion_completa: Mapped[str] = Column(String(1000), nullable=False)
    ciudad_id: Mapped[int] = Column(Integer, ForeignKey("ciudad.id"), nullable=False)
    ciudad = relationship("Ciudad")
    provincia: Mapped[str] = Column(String(100), nullable=False)
    location: Mapped[str] = Column(
        Geometry(geometry_type="POINT", srid=4326), nullable=True
    )
    estado_conservacion: Mapped[str] = Column(String(20), nullable=False)
    anio_inauguracion: Mapped[int] = Column(Integer, nullable=False)
    fecha_registro: Mapped[datetime] = Column(
        DateTime, nullable=False, default=argentina_datetime
    )
    visible: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    eliminado: Mapped[bool] = Column(Boolean, nullable=False, default=False)
    historiales = relationship("HistorialSitio", back_populates="sitio")

    categorias_asociadas = relationship(
        "SitioSeComponeCategoria", back_populates="sitio", cascade="all, delete-orphan"
    )

    sitio_compuesto_por_tag = relationship(
        "Sitio_compuesto_por_tag", back_populates="sitios_historicos"
    )
    usuarios_favoritos = relationship(
        "UsuarioTieneSitioFavorito", back_populates="sitio"
    )

    imagenes_relacionadas = relationship(
        "ImagenSitio",
        back_populates="sitio",
        cascade="all, delete-orphan",
        order_by="ImagenSitio.orden, ImagenSitio.id",
    )

    def __repr__(self) -> str:
        return f"<SitioHistorico(id={self.id}, nombre={self.nombre}, ciudad={self.ciudad.nombre if self.ciudad else None}, provincia={self.provincia}, visible={self.visible})>"

    @property
    def imagen_portada(self):
        """Retorna la imagen marcada como portada o None si no hay ninguna marcada"""
        if not self.imagenes_relacionadas:
            return None

        # Buscar imagen marcada como portada
        for img in self.imagenes_relacionadas:
            if img.es_portada:
                return img

        return None

    @property
    def lat(self) -> float:
        if self.location:
            punto = to_shape(self.location)
            return punto.y
        return None

    @property
    def lon(self) -> float:
        if self.location:
            punto = to_shape(self.location)
            return punto.x
        return None

    @property
    def tags_nombres(self):
        """
        Devuelve una lista de hasta 5 nombres de tags asociados al sitio.
        """
        if hasattr(self, "sitio_compuesto_por_tag"):
            tags = [sct.tag.nombre for sct in self.sitio_compuesto_por_tag if sct.tag]
            return tags[:5]
        return []

    def to_dict(self):
        # Si el sitio tiene un rating calculado por subquery, úsalo; si no, calcula como antes
        rating = getattr(self, '_rating_subquery', None)
        if rating is None:
            session = None
            try:
                session = object_session(self)
            except Exception:
                pass
            if session:
                avg = session.query(func.avg(Reseña.puntuacion)).filter(
                    Reseña.id_sitio == self.id,
                    Reseña.aprobada == True,
                    Reseña.borrado == False
                ).scalar()
                rating = float(avg) if avg is not None else None
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion_breve": self.descripcion_breve,
            "descripcion_completa": self.descripcion_completa,
            "ciudad": self.ciudad.nombre if self.ciudad else None,
            "provincia": self.provincia,
            "estado_conservacion": self.estado_conservacion,
            "anio_inauguracion": self.anio_inauguracion,
            "categorias": [sc.categoria_nombre for sc in self.categorias_asociadas],
            "fecha_registro": (
                self.fecha_registro.isoformat() if self.fecha_registro else None
            ),
            "visible": self.visible,
            "lat": self.lat,
            "lon": self.lon,
            "tags": self.tags_nombres,
            "rating": rating,
        }
