from src.core.categorias import services


def run():
    categorias_iniciales = [
        {"nombre": "Edificio"},
        {"nombre": "Conjunto"},
        {"nombre": "Arquitectura"},
        {"nombre": "Infraestructura"},
        {"nombre": "Arquitectura moderna"},
        {"nombre": "Gotico"},
        {"nombre": "Patrimonio"},
    ]

    from src.core.categorias import services

    for categoria_data in categorias_iniciales:
        pude, text, categoria = services.create(categoria_data["nombre"])
        print(text)
        print(categoria)
