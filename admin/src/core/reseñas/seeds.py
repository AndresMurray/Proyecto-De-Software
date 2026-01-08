from datetime import datetime
from src.core.reseñas.repository import create_reseña


def run():
    """
    Crea reseñas de ejemplo asociadas a usuarios y sitios existentes.
    """
    reseñas_iniciales = [
        {
            "descripcion": "Excelente lugar para visitar en familia.",
            "created_at": datetime(2023, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Aprobada",
        },
        {
            "descripcion": "Muy bien conservado y con mucha historia.",
            "created_at": datetime(2022, 6, 2, 10, 0),
            "borrado": False,
            "id_persona": 3,  # editor@ejemplo.com
            "id_sitio": 2,  # Manzana Jesuítica
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Aprobada",
        },
        {
            "descripcion": "El personal fue muy amable durante la visita.",
            "created_at": datetime(2021, 7, 15, 16, 45),
            "borrado": False,
            "id_persona": 2,  # admin@ejemplo.com
            "id_sitio": 3,  # Catedral de la Ciudad
            "aprobada": False,
            "puntuacion": 1,
            "estado": "Pendiente",
            "puntuacion": 5,
            "estado": "Aprobada",
        },
        {
            "descripcion": "El puente necesita restauración, pero es muy pintoresco.",
            "created_at": datetime(2020, 8, 20, 12, 0),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 4,  # Puente Viejo
            "aprobada": False,
            "puntuacion": 3,
            "estado": "Rechazada",
            "motivo": "El puente está en mal estado y no es seguro para los visitantes.",
        },
        {
            "descripcion": "El personal podria mejorar su trato con los turistas.",
            "created_at": datetime(2019, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Venir con tiempo .",
            "created_at": datetime(2018, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 2,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": " Venir con tiempo para apreciar todo lo que puede ofrecer.",
            "created_at": datetime(2017, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Excelente lugar para ?¿.",
            "created_at": datetime(2016, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 3,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": " Impresionante lo bien conservado que esta.",
            "created_at": datetime(2015, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 4,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Aca lavan plata.",
            "created_at": datetime(2023, 7, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "No lo recomiendo.",
            "created_at": datetime(2023, 9, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 3,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Buen plan de fin de semana.",
            "created_at": datetime(2023, 10, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 2,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Excelente lugar para visitar solo.",
            "created_at": datetime(2023, 5, 10, 13, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 2,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Increible.",
            "created_at": datetime(2023, 5, 10, 12, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Sobrevalorado .",
            "created_at": datetime(2023, 5, 10, 14, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 3,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Vi mejores.",
            "created_at": datetime(2023, 5, 10, 14, 33),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 2,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "Esta bueno.",
            "created_at": datetime(2023, 5, 10, 11, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 4,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
        {
            "descripcion": "No sabe no contesta.",
            "created_at": datetime(2023, 5, 10, 9, 30),
            "borrado": False,
            "id_persona": 4,  # usuario@ejemplo.com
            "id_sitio": 1,  # Cabildo de Córdoba
            "aprobada": True,
            "puntuacion": 5,
            "estado": "Pendiente",
        },
    ]

    for data in reseñas_iniciales:
        ok, msg, reseña_obj = create_reseña(data)
        print(msg)
        print(reseña_obj)
