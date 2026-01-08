from flask_restful import Resource
from flask import request
from marshmallow import ValidationError
from src.core.imagen_sitio import get_imagenes_by_sitio, get_imagen_portada_by_sitio

from src.core.sitios_historicos import (
    search_sitios_service,
    search_sitios_any_service,
    search_sitios_advance_service,
    create_sitio_service,
    get_sitio_service,
)
from src.api.schemas.sites import schema, schema_many
from src.api.helpers.jwt_helper import require_jwt
from src.api.helpers.helpers import parse_pagination_args, require_json
from src.api.schemas.images import schema as image_schema


class SitesListResource(Resource):

    def get(self):
        # Parse query params
        page, per_page = parse_pagination_args()
        name = request.args.get("name")
        description = request.args.get("description")
        city = request.args.get("city")
        province = request.args.get("province")
        tags = request.args.get("tags")
        estado_conservacion = request.args.get("estado_conservacion")
        order_by = request.args.get("order_by", "latest")
        order_dir_param = request.args.get("order_dir", None)
        lat = request.args.get("lat", type=float)
        long = request.args.get("long", type=float)
        radius = request.args.get("radius", type=float)

        # Parse tags param (comma-separated) and pass as 'tags' to the service
        tags_list = [t.strip() for t in tags.split(",")] if tags else None
        # Parse estado_conservacion param (comma-separated)
        estado_list = [e.strip() for e in estado_conservacion.split(",")] if estado_conservacion else None

        order_map = {
            "latest": ("fecha_registro", "desc"),
            "oldest": ("fecha_registro", "asc"),
            "nombre": ("nombre", "asc"),
            "rating": ("rating", None),
            "rating-desc": ("rating", "desc"),
            "rating-asc": ("rating", "asc"),
        }
        order_field, default_dir = order_map.get(order_by, ("fecha_registro", "desc"))
        order_dir = order_dir_param or default_dir or "desc"

        # Usar search_sitios_any_service que soporta listas para estado_conservacion
        sitios, total = search_sitios_any_service(
            texto=name or description,
            ciudad=city,
            tags=tags_list,
            estado_conservacion=estado_list,
            order_by=order_field,
            order_dir=order_dir,
            page=page,
            page_size=per_page,
        )

        data = schema_many.dump(sitios)
        meta = {"count": len(data), "total": total, "page": page, "per_page": per_page}
        return {"meta": meta, "data": data}, 200

    @require_jwt
    @require_json
    def post(self):
        json_data = request.get_json(force=False, silent=False)
        try:
            sitio_data = schema.load(json_data)
        except ValidationError as err:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": err.messages,
                }
            }, 400

        ok, msg, obj = create_sitio_service(sitio_data)
        if not ok:
            return {"error": {"code": "invalid_data", "message": msg}}, 400
        return schema.dump(obj), 201


class SitesSearchAnyResource(Resource):
    """Endpoint nuevo para búsquedas tipo OR: nombre OR etiqueta OR ciudad.
    Devuelve la misma estructura que SitesListResource para facilitar consumo.
    """

    def get(self):
        page, per_page = parse_pagination_args()
        q = (
            request.args.get("q")
            or request.args.get("texto")
            or request.args.get("name")
        )
        # Preferimos ciudad (city) como filtro, no provincia
        city = request.args.get("city") or request.args.get("ciudad")
        tags = request.args.get("tags")
        estado_conservacion = request.args.get("estado_conservacion")
        order_by = request.args.get("order_by", "latest")
        order_dir_param = request.args.get("order_dir", None)

        tags_list = [t.strip() for t in tags.split(",")] if tags else None
        # Parse estado_conservacion param (comma-separated)
        estado_list = [e.strip() for e in estado_conservacion.split(",")] if estado_conservacion else None

        order_map = {
            "latest": ("fecha_registro", "desc"),
            "oldest": ("fecha_registro", "asc"),
            "nombre": ("nombre", "asc"),
            "rating": ("rating", None),
            "rating-desc": ("rating", "desc"),
            "rating-asc": ("rating", "asc"),
        }
        order_field, default_dir = order_map.get(order_by, ("fecha_registro", "desc"))
        order_dir = order_dir_param or default_dir or "desc"

        sitios, total = search_sitios_any_service(
            texto=q,
            ciudad=city,
            tags=tags_list,
            estado_conservacion=estado_list,
            order_by=order_field,
            order_dir=order_dir,
            page=page,
            page_size=per_page,
        )

        data = schema_many.dump(sitios)
        meta = {"count": len(data), "total": total, "page": page, "per_page": per_page}
        return {"meta": meta, "data": data}, 200


class SiteResource(Resource):

    def get(self, site_id):
        sitio = get_sitio_service(site_id)
        if not sitio:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404
        return schema.dump(sitio), 200


class SitesAdvancedSearchResource(Resource):
    """Endpoint para búsqueda avanzada con múltiples filtros y búsqueda geoespacial"""

    def get(self):
        # Parsear parámetros de paginación
        page, per_page = parse_pagination_args()

        # Parámetros de búsqueda
        name = request.args.get("name")
        description = request.args.get("description")
        city = request.args.get("city")
        province = request.args.get("province")
        tags = request.args.get("tags")  # CSV de tags
        # Allow either 'estado_conservacion' or legacy 'estado' as query params
        estado_conservacion = request.args.get("estado_conservacion") or request.args.get("estado")  # CSV de estados

        # Parámetros geoespaciales
        lat = request.args.get("lat", type=float)
        lng = request.args.get("lng", type=float)
        radius_km = request.args.get("radius_km", type=float)

        # Parse CSV params
        tags_list = [t.strip() for t in tags.split(",")] if tags else None
        estado_list = [e.strip() for e in estado_conservacion.split(",")] if estado_conservacion else None
        
        # Ordenamiento
        order_by = request.args.get("order_by", "latest")
        order_dir_param = request.args.get("order_dir", None)

        order_map = {
            "latest": ("fecha_registro", "desc"),
            "oldest": ("fecha_registro", "asc"),
            "nombre": ("nombre", "asc"),
            "rating": ("rating", None),
            "rating-desc": ("rating", "desc"),
            "rating-asc": ("rating", "asc"),
        }
        order_field, default_dir = order_map.get(order_by, ("fecha_registro", "desc"))
        order_dir = order_dir_param or default_dir or "desc"

        # Call service with error handling so we can return useful debug info when developing
        try:
            params_debug = {
                "name": name,
                "city": city,
                "province": province,
                "tags": tags,
                "estado_conservacion": estado_conservacion,
                "lat": lat,
                "lng": lng,
                "radius_km": radius_km,
                "order_by": order_field,
                "order_dir": order_dir,
                "page": page,
                "per_page": per_page,
            }
            print(f"SitesAdvancedSearchResource.get() called with: {params_debug}")

            sitios, total = search_sitios_advance_service(
                texto=name or description,
                ciudad=city,
                provincia=province,
                tags=tags_list,
                estado_conservacion=estado_list,
                lat=lat,
                lng=lng,
                radius_km=radius_km,
                order_by=order_field,
                order_dir=order_dir,
                page=page,
                page_size=per_page,
            )

            data = schema_many.dump(sitios)
            meta = {
                "count": len(data),
                "total": total,
                "page": page,
                "per_page": per_page,
            }
            return {"meta": meta, "data": data}, 200
        except Exception as e:
            # Log details and return a helpful 500 response during development
            import traceback

            traceback.print_exc()
            print(f"Error while processing advanced_search with args: {request.args}")
            return {"error": {"code": "internal_server_error", "message": str(e)}}, 500


class ImagesResource(Resource):
    def get(self, site_id):
        data = get_imagenes_by_sitio(site_id)
        result = image_schema.dump(data, many=True)
        return {"data": result}, 200


class SiteCoverImageResource(Resource):
    def get(self, site_id):
        imagen = get_imagen_portada_by_sitio(site_id)
        if not imagen:
            imagenes = get_imagenes_by_sitio(site_id)
            if imagenes:
                imagen = imagenes[0]
            else:
                return {"message": "No se encontró imagen para este sitio"}, 404
        result = image_schema.dump(imagen)
        return {"url": result.get("url", "")}