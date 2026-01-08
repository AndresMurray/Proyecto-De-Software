from src.core.sitio_se_compone_categoria.repository import create_sitio_categoria
from src.core.sitios_historicos import services as sitios_services
from src.core.categorias import services as categorias_services


def run():
    relaciones = [
        (1, "Edificio"),
        (2, "Conjunto"),
        (3, "Arquitectura"),
        (4, "Infraestructura"),
        (1, "Patrimonio"),
    ]
    for id_sitio, categoria_nombre in relaciones:
        # Buscar el sitio usando el service
        sitio = sitios_services.get_sitio_service(id_sitio)
        # Buscar la categoría usando el service
        categoria = categorias_services.get_categoria_by_nombre(categoria_nombre)
        if sitio and categoria:
            rel = create_sitio_categoria(sitio.id, categoria.nombre)
            print(
                f"Relación creada: sitio={sitio.nombre} (id={sitio.id}), categoria={categoria.nombre}"
            )
        else:
            if not sitio:
                print(f"Sitio no encontrado: {id_sitio}")
            if not categoria:
                print(f"Categoría no encontrada: {categoria_nombre}")
