from marshmallow import Schema, fields, validate, post_load, pre_dump


class ImageSchema(Schema):
    """Marshmallow schema para Imagen_Sitio.

    Uso:
      - `ImageSchema().dump(obj)` para serializar un modelo SitioHistorico a JSON.
      - `ImageSchema().load(json)` para validar input (por ejemplo creación/edición).
    """

    # id = fields.Int(dump_only=True)
    # nombre = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    # descripcion_breve = fields.Str(required=True, validate=validate.Length(max=255))
    # descripcion_completa = fields.Str(required=True, validate=validate.Length(max=1000))
    # ciudad_id = fields.Int(required=True, data_key="ciudad_id")
    # ciudad = fields.Str(dump_only=True)
    # provincia = fields.Str(required=True, validate=validate.Length(max=100))
    # estado_conservacion = fields.Str(required=True, validate=validate.Length(max=20))
    # anio_inauguracion = fields.Int(required=True, validate=validate.Range(min=0, max=3000))
    # fecha_registro = fields.DateTime(dump_only=True)
    # visible = fields.Bool(load_default=False)
    # eliminado = fields.Bool(dump_only=True)

    # atributos de imagen
    # id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    # sitio_id: Mapped[int] = Column(Integer, ForeignKey("sitios_historicos.id"), nullable=False)
    # url: Mapped[str] = Column(String(500), nullable=False)
    # titulo: Mapped[str] = Column(String(200), nullable=True)
    # descripcion: Mapped[str] = Column(String(1000), nullable=True)
    # es_portada: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    # orden: Mapped[int] = Column(Integer, default=0, nullable=False)
    # fecha_creacion: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False)

    id = fields.Int(dump_only=True)
    sitio_id = fields.Int(required=True, data_key="sitio_id")
    url = fields.Str(required=True, validate=validate.Length(max=500))
    titulo = fields.Str(validate=validate.Length(max=200), allow_none=True)
    descripcion = fields.Str(validate=validate.Length(max=1000), allow_none=True)
    es_portada = fields.Bool(load_default=False)
    orden = fields.Int(load_default=0)
    fecha_creacion = fields.DateTime(dump_only=True)

    @pre_dump
    def prepare_obj(self, obj, **kwargs):
        """Preparar objeto antes de serializar: mapear relaciones a campos simples."""

        obj.url = obj.get_url_presignada() or ""

        return obj

    @post_load
    def make_dict(self, data, **kwargs):
        """Normalizar datos cargados: eliminar campos de solo dump y mantener lat/lon como floats.

        No construimos instancias ORM aquí; devolvemos un dict listo para el repositorio.
        """
        # Eliminar keys no aplicables para creación
        data.pop("id", None)
        data.pop("fecha_creacion", None)
        return data


schema = ImageSchema()
schema_many = ImageSchema(many=True)
