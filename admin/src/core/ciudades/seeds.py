from src.core.ciudades import services


def run():
    ciudades_iniciales = [
        # Buenos Aires
        {"nombre": "La Plata", "nombre_provincia": "Buenos Aires"},
        {"nombre": "Mar del Plata", "nombre_provincia": "Buenos Aires"},
        {"nombre": "Bahía Blanca", "nombre_provincia": "Buenos Aires"},
        {"nombre": "Tandil", "nombre_provincia": "Buenos Aires"},
        {"nombre": "Lomas de Zamora", "nombre_provincia": "Buenos Aires"},
        # Salta
        {"nombre": "Salta", "nombre_provincia": "Salta"},
        {"nombre": "Orán", "nombre_provincia": "Salta"},
        {"nombre": "San Ramón de la Nueva Orán", "nombre_provincia": "Salta"},
        {"nombre": "Cafayate", "nombre_provincia": "Salta"},
        {"nombre": "Embarcación", "nombre_provincia": "Salta"},
        # Río Negro
        {"nombre": "Bariloche", "nombre_provincia": "Rio Negro"},
        {"nombre": "Viedma", "nombre_provincia": "Rio Negro"},
        {"nombre": "General Roca", "nombre_provincia": "Rio Negro"},
        {"nombre": "San Carlos de Bariloche", "nombre_provincia": "Rio Negro"},
        {"nombre": "Cipolletti", "nombre_provincia": "Rio Negro"},
        # Ciudades requeridas por sitios históricos
        {"nombre": "Córdoba", "nombre_provincia": "Córdoba"},
        {"nombre": "Ciudad Central", "nombre_provincia": "Provincia Norte"},
        {"nombre": "Villa Río", "nombre_provincia": "Provincia Sur"},
    ]

    for ciudad_data in ciudades_iniciales:
        print(ciudad_data)
        pudo, text, ciudad = services.create_city(ciudad_data)
        print(text)
        print(ciudad)
