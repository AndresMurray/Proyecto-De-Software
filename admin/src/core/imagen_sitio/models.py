from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship, Mapped
from src.core.database import Base
from flask import current_app
from datetime import timedelta


class ImagenSitio(Base):
    """Modelo para imágenes de sitios históricos"""

    __tablename__ = "imagen_sitio"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    sitio_id: Mapped[int] = Column(
        Integer, ForeignKey("sitios_historicos.id"), nullable=False
    )
    url: Mapped[str] = Column(String(500), nullable=False)
    titulo: Mapped[str] = Column(String(200), nullable=True)
    descripcion: Mapped[str] = Column(String(1000), nullable=True)
    es_portada: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    orden: Mapped[int] = Column(Integer, default=0, nullable=False)
    fecha_creacion: Mapped[datetime] = Column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Relación con SitioHistorico
    sitio = relationship("SitioHistorico", back_populates="imagenes_relacionadas")

    def get_url_presignada(self, expiry=timedelta(hours=1)):
        """
        Genera una URL presignada para acceder a la imagen en MinIO

        Args:
            expiry: Tiempo de expiración de la URL (default: 1 hora)

        Returns:
            str: URL presignada para acceder a la imagen
        """
        try:
            bucket_name = current_app.config["MINIO_BUCKET"]
            client = current_app.storage

            url = client.presigned_get_object(
                bucket_name=bucket_name, object_name=self.url, expires=expiry
            )
            return url
        except Exception as e:
            print(f"Error generando URL presignada: {e}")
            return None

    def __repr__(self) -> str:
        return f"<ImagenSitio(id={self.id}, sitio_id={self.sitio_id}, url={self.url})>"
