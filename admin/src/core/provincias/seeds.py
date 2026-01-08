from src.core.provincias import services


def run():
    provincias_iniciales = [
        "Buenos Aires",
        "Salta",
        "Rio Negro",
        "Córdoba",
        "Provincia Norte",
        "Provincia Sur",
    ]

    for provincia_data in provincias_iniciales:
        pude, text, provincia = services.create_provincia(provincia_data)
        print(text)
        print(provincia)
