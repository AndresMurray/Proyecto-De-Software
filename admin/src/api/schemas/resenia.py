from marshmallow_sqlalchemy import SQLAlchemyAutoSchema, auto_field
from marshmallow import validate, fields
from src.core.reseñas.models import Reseña
from src.core.usuarios.models import Usuario


class UsuarioBasicoSchema(SQLAlchemyAutoSchema):
    """Schema simplificado para datos básicos del usuario en reseñas."""

    class Meta:
        model = Usuario
        fields = ("id", "nombre", "apellido")


class ReseniaSchema(SQLAlchemyAutoSchema):
    """Schema para serialización y validación de reseñas."""

    class Meta:
        model = Reseña
        load_instance = True
        include_fk = True
        exclude = ("aprobada", "borrado", "motivo")

    descripcion = auto_field(required=True, validate=validate.Length(min=20, max=1000))
    puntuacion = auto_field(required=True, validate=validate.Range(min=1, max=5))
    id_persona = auto_field(required=True)
    id_sitio = auto_field(required=True)
    created_at = auto_field(dump_only=True)
    estado = auto_field(
        dump_only=True
    )  # Solo se serializa (dump), no se requiere al crear (load)

    # Campos anidados del usuario
    persona = fields.Nested(UsuarioBasicoSchema, dump_only=True)
