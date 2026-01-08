from marshmallow import Schema, fields


class FavouriteSchema(Schema):
    """Schema para serializar sitios favoritos."""

    # Campos del SitioHistorico
    id = fields.Int(dump_only=True, attribute="sitio.id")
    nombre = fields.Str(attribute="sitio.nombre")
    descripcion_breve = fields.Str(attribute="sitio.descripcion_breve")
    descripcion_completa = fields.Str(attribute="sitio.descripcion_completa")
    ciudad_id = fields.Int(attribute="sitio.ciudad_id")
    ciudad = fields.Str(attribute="sitio.ciudad.nombre")
    provincia = fields.Str(attribute="sitio.provincia")
    estado_conservacion = fields.Str(attribute="sitio.estado_conservacion")
    anio_inauguracion = fields.Int(attribute="sitio.anio_inauguracion")
    longitud = fields.Float(attribute="sitio.longitud")
    latitud = fields.Float(attribute="sitio.latitud")

    # Campos específicos del favorito
    fecha_agregado = fields.DateTime(attribute="created_at", dump_only=True)


# Instancias del schema
favourite_schema = FavouriteSchema()
favourite_schema_many = FavouriteSchema(many=True)
