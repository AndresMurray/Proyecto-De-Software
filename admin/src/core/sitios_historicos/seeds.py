from src.core.sitios_historicos.repository import create_sitio
from src.core.ciudades.repository import get_city_by_nombre
from src.core.sitios_historicos.models import SitioHistorico
from geoalchemy2.elements import WKTElement
from datetime import datetime


def run():
    sitios_iniciales = [
        {
            "nombre": "Cabildo de Córdoba",
            "descripcion_breve": "Edificio histórico en el centro de Córdoba.",
            "descripcion_completa": "El Cabildo de Córdoba es uno de los edificios más emblemáticos de la ciudad, construido en el siglo XVIII.",
            "ciudad": "Córdoba",
            "provincia": "Córdoba",
            "lat": -31.4167,
            "lng": -64.1833,
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1786,
            "categoria": "Edificio",
            "fecha_registro": datetime.utcnow(),
            "visible": True,
            "eliminado": False,
        },
        {
            "nombre": "Cabildo de Córdoba2",
            "descripcion_breve": "Edificio histórico en el centro de Córdoba2.",
            "descripcion_completa": "El Cabildo de Córdoba es uno de los edificios más emblemáticos de la ciudad, construido en el siglo XVIII.",
            "ciudad": "Córdoba",
            "provincia": "Córdoba",
            "lat": -31.4167,
            "lng": -69.1833,
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1789,
            "categoria": "Edificio",
            "fecha_registro": datetime.utcnow(),
            "visible": True,
            "eliminado": False,
        },
        {
            "nombre": "Cabildo de Córdoba3",
            "descripcion_breve": "Edificio histórico en el centro de Córdoba3.",
            "descripcion_completa": "El Cabildo de Córdoba es uno de los edificios más emblemáticos de la ciudad, construido en el siglo XVIII.",
            "ciudad": "Córdoba",
            "provincia": "Córdoba",
            "lat": -31.4167,
            "lng": -70.1833,
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1791,
            "categoria": "Edificio",
            "fecha_registro": datetime.utcnow(),
            "visible": True,
            "eliminado": False,
        },
        {
            "nombre": "Manzana Jesuítica",
            "descripcion_breve": "Conjunto arquitectónico Patrimonio Mundial.",
            "descripcion_completa": "La Manzana Jesuítica incluye la iglesia, el colegio y la residencia, declarados Patrimonio Mundial por la UNESCO.",
            "ciudad": "Córdoba",
            "provincia": "Córdoba",
            "lat": -31.4201,
            "lng": -55.1888,
            "estado_conservacion": "Excelente",
            "anio_inauguracion": 1610,
            "categoria": "Conjunto",
            "fecha_registro": datetime.utcnow(),
            "visible": True,
            "eliminado": False,
        },
        {
            "nombre": "Catedral de la Ciudad",
            "descripcion_breve": "Iglesia histórica en el centro.",
            "descripcion_completa": "La catedral fue construida en 1800 y es un ícono arquitectónico.",
            "ciudad": "Ciudad Central",
            "provincia": "Provincia Norte",
            "lat": -31.4167,
            "lng": -64.1833,
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1800,
            "categoria": "Arquitectura",
            "fecha_registro": datetime(2020, 1, 1),
            "visible": True,
            "eliminado": False,
        },
        {
            "nombre": "Puente Viejo",
            "descripcion_breve": "Puente colonial sobre el río.",
            "descripcion_completa": "Construido en 1850, conecta dos barrios históricos.",
            "ciudad": "Villa Río",
            "provincia": "Provincia Sur",
            "lat": -32.0000,
            "lng": -65.0000,
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1850,
            "categoria": "Infraestructura",
            "fecha_registro": datetime(2021, 5, 10),
            "visible": False,
            "eliminado": False,
        },
        {
            "nombre": "Puente Viejo1",
            "descripcion_breve": "Puente colonial sobre el río.",
            "descripcion_completa": "Construido en 1850, conecta dos barrios históricos.",
            "ciudad": "Villa Río",
            "provincia": "Provincia Sur",
            "lat": -32.0000,
            "lng": -65.0000,
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1850,
            "categoria": "Infraestructura",
            "fecha_registro": datetime(2021, 5, 10),
            "visible": False,
            "eliminado": False,
        },
        {
            "nombre": "Puente Viejo2",
            "descripcion_breve": "Puente colonial sobre el río.",
            "descripcion_completa": "Construido en 1850, conecta dos barrios históricos.",
            "ciudad": "Villa Río",
            "provincia": "Provincia Sur",
            "lat": -32.0000,
            "lng": -65.0000,
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1850,
            "categoria": "Infraestructura",
            "fecha_registro": datetime(2021, 5, 10),
            "visible": False,
            "eliminado": False,
        },
         {
            "nombre": "Puente Viejo3",
            "descripcion_breve": "Puente colonial sobre el río.",
            "descripcion_completa": "Construido en 1850, conecta dos barrios históricos.",
            "ciudad": "Villa Río",
            "provincia": "Provincia Sur",
            "lat": -32.0000,
            "lng": -65.0000,
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1850,
            "categoria": "Infraestructura",
            "fecha_registro": datetime(2021, 5, 10),
            "visible": False,
            "eliminado": False,
        },
         {
            "nombre": "Puente Viejo4",
            "descripcion_breve": "Puente colonial sobre el río.",
            "descripcion_completa": "Construido en 1850, conecta dos barrios históricos.",
            "ciudad": "Villa Río",
            "provincia": "Provincia Sur",
            "lat": -32.0000,
            "lng": -65.0000,
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1850,
            "categoria": "Infraestructura",
            "fecha_registro": datetime(2021, 5, 10),
            "visible": False,
            "eliminado": False,
        },
    ]

    for sitio_data in sitios_iniciales:
        ciudad_obj = get_city_by_nombre(sitio_data["ciudad"], sitio_data["provincia"])
        if not ciudad_obj:
            print(
                f"No se encontró la ciudad {sitio_data['ciudad']} en provincia {sitio_data['provincia']}"
            )
            continue
        location = WKTElement(
            f"POINT({sitio_data['lng']} {sitio_data['lat']})", srid=4326
        )
        sitio = SitioHistorico(
            nombre=sitio_data["nombre"],
            descripcion_breve=sitio_data["descripcion_breve"],
            descripcion_completa=sitio_data["descripcion_completa"],
            ciudad_id=ciudad_obj.id,
            provincia=sitio_data["provincia"],
            location=location,
            estado_conservacion=sitio_data["estado_conservacion"],
            anio_inauguracion=sitio_data["anio_inauguracion"],
            fecha_registro=sitio_data["fecha_registro"],
            visible=sitio_data["visible"],
            eliminado=sitio_data["eliminado"],
        )
        ok, msg, sitio_obj = create_sitio(sitio)
        print(msg)
        print(sitio_obj)
        if ok and sitio_obj:
            from src.core.sitio_se_compone_categoria.repository import (
                create_sitio_categoria,
            )

            rel = create_sitio_categoria(sitio_obj.id, sitio_data["categoria"])
            print(f"Relación sitio-categoría creada: {rel}")
