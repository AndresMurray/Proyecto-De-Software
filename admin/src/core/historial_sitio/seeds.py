from src.core.historial_sitio import repository
from src.core.historial_sitio.models import HistorialSitio
from datetime import datetime, timedelta
import random


def run():
    # Crear fechas variadas en los últimos 3 meses
    base_date = datetime.now()

    # Generar historiales con fechas variadas
    usuarios = [1, 2, 3, 4]
    acciones = [
        "CREACION",
        "EDICION",
        "ELIMINACION",
        "CAMBIO_DE_ESTADO",
        "CAMBIO_DE_TAGS",
    ]
    sitios = [1, 2, 3, 4]

    historial_sitios_iniciales = []

    # Generar 50 historiales con fechas variadas en los últimos 90 días
    for i in range(50):
        dias_atras = random.randint(1, 90)
        horas = random.randint(0, 23)
        minutos = random.randint(0, 59)
        segundos = random.randint(0, 59)

        historial = {
            "id_usuario": random.choice(usuarios),
            "id_sitio": random.choice(sitios),
            "tipo_de_accion": random.choice(acciones),
            "made_at": base_date
            - timedelta(
                days=dias_atras, hours=horas, minutes=minutos, seconds=segundos
            ),
        }
        historial_sitios_iniciales.append(historial)

    # Agregar algunos historiales específicos para el sitio 1 con fechas recientes
    historiales_sitio_1 = [
        {
            "id_usuario": 1,
            "id_sitio": 1,
            "tipo_de_accion": "CREACION",
            "made_at": base_date - timedelta(days=7, hours=10, minutes=30),
        },
        {
            "id_usuario": 2,
            "id_sitio": 1,
            "tipo_de_accion": "EDICION",
            "made_at": base_date - timedelta(days=5, hours=14, minutes=15),
        },
        {
            "id_usuario": 1,
            "id_sitio": 1,
            "tipo_de_accion": "CAMBIO_DE_ESTADO",
            "made_at": base_date - timedelta(days=3, hours=9, minutes=45),
        },
        {
            "id_usuario": 3,
            "id_sitio": 1,
            "tipo_de_accion": "CAMBIO_DE_TAGS",
            "made_at": base_date - timedelta(days=1, hours=16, minutes=20),
        },
        {
            "id_usuario": 4,
            "id_sitio": 1,
            "tipo_de_accion": "EDICION",
            "made_at": base_date - timedelta(hours=2, minutes=10),
        },
    ]

    historial_sitios_iniciales.extend(historiales_sitio_1)

    for historial_sitio_data in historial_sitios_iniciales:
        pude, text, historial_sitio = repository.create_historial_sitio(
            HistorialSitio(**historial_sitio_data)
        )
        print(f"Creado: {pude} - {text}")
        if historial_sitio:
            print(
                f"  Sitio: {historial_sitio.id_sitio}, Usuario: {historial_sitio.id_usuario}, Acción: {historial_sitio.tipo_de_accion}, Fecha: {historial_sitio.made_at}"
            )
