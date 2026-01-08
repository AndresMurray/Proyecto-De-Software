from marshmallow import Schema, fields, validate, post_load, pre_dump


class SiteSchema(Schema):
    """Marshmallow schema para SitioHistorico.

    Uso:
      - `SiteSchema().dump(obj)` para serializar un modelo SitioHistorico a JSON.
      - `SiteSchema().load(json)` para validar input (por ejemplo creación/edición).
    """

    id = fields.Int(dump_only=True)
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    descripcion_breve = fields.Str(required=True, validate=validate.Length(max=255))
    descripcion_completa = fields.Str(required=True, validate=validate.Length(max=1000))
    ciudad_id = fields.Int(required=True, data_key="ciudad_id")
    ciudad = fields.Str(dump_only=True)
    provincia = fields.Str(required=True, validate=validate.Length(max=100))
    estado_conservacion = fields.Str(required=True, validate=validate.Length(max=20))
    anio_inauguracion = fields.Int(
        required=True, validate=validate.Range(min=0, max=3000)
    )
    fecha_registro = fields.DateTime(dump_only=True)
    visible = fields.Bool(load_default=False)
    eliminado = fields.Bool(dump_only=True)

    # Serialización de categorías asociadas como lista de strings
    categorias = fields.List(fields.Str(), dump_only=True)

    #  AGREGAR: Serialización de tags asociados como lista de strings
    tags = fields.List(fields.Str(), dump_only=True)

    # Rating promedio calculado desde reseñas
    rating_promedio = fields.Float(dump_only=True, allow_none=True)

    # Lat/Lon para serializar o aceptar en input (opcional)
    lat = fields.Float(allow_none=True)
    lon = fields.Float(allow_none=True)

    @pre_dump
    def prepare_obj(self, obj, **kwargs):
        """Preparar objeto antes de serializar: mapear relaciones a campos simples."""
        # ciudad puede ser un objeto; si existe, exponer su nombre
        try:
            if hasattr(obj, "ciudad") and obj.ciudad:
                obj.ciudad = getattr(obj.ciudad, "nombre", obj.ciudad)
        except Exception:
            # no detener la serialización por un fallo menor
            pass

        # categorias_asociadas -> lista de nombres
        try:
            if hasattr(obj, "categorias_asociadas"):
                obj.categorias = [
                    getattr(sc, "categoria_nombre", str(sc))
                    for sc in obj.categorias_asociadas
                ]
        except Exception:
            obj.categorias = []

        #  AGREGAR: sitio_compuesto_por_tag -> lista de nombres de tags
        try:
            if hasattr(obj, "sitio_compuesto_por_tag") and obj.sitio_compuesto_por_tag:
                obj.tags = [
                    sct.tag.nombre for sct in obj.sitio_compuesto_por_tag if sct.tag
                ]
            else:
                obj.tags = []
        except Exception:
            obj.tags = []

        # lat/lon properties pueden existir en el modelo
        try:
            if hasattr(obj, "lat"):
                obj.lat = obj.lat
            if hasattr(obj, "lon"):
                obj.lon = obj.lon
        except Exception:
            pass

        return obj

    @post_load
    def make_dict(self, data, **kwargs):
        """Normalizar datos cargados: eliminar campos de solo dump y mantener lat/lon como floats.

        No construimos instancias ORM aquí; devolvemos un dict listo para el repositorio.
        """
        # Eliminar keys no aplicables para creación
        data.pop("id", None)
        data.pop("ciudad", None)
        data.pop("fecha_registro", None)
        data.pop("eliminado", None)
        data.pop("categorias", None)
        data.pop("tags", None)  #  AGREGAR: Eliminar tags en post_load
        data.pop("rating_promedio", None)  # Eliminar rating_promedio en post_load
        return data


schema = SiteSchema()
schema_many = SiteSchema(many=True)
