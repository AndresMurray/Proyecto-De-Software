from src.core.sitio_compuesto_por_tag import services


def run():
    asignaciones_iniciales = [
        ("1", "1"),
        ("2", "2"),
        ("3", "3"),
    ]
    for tag_id, sitio_id in asignaciones_iniciales:
        asignacion = services.create(sitio_id, tag_id)
        print(asignacion)
