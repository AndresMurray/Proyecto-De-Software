from src.core import usuarios
from src.core.sitios_historicos import repository as sitios_repo
from src.core.usuario_tiene_sitios_favoritos import services as fav_service


def run():
    """Crea favoritos de ejemplo llamando al service.

    Busca usuarios por email y sitios por nombre (usa search_sitios) y
    añade la relación favorito mediante el servicio.
    """
    # Mapeo de ejemplo: email -> lista de sitios. Cada entrada puede ser:
    #  - un int (sitio_id) -> se buscará directamente por id
    #  - un str (nombre del sitio) -> se buscará por texto/nombre
    favourites_map = {
        1: [1, 2],
        2: [3],
        3: [4, 5],
    }

    for user_id, sitios in favourites_map.items():
        for sitio_id in sitios:
            # Llamar al servicio pasando IDs (service maneja existencia previa)
            res = fav_service.add_favourite_user(user_id, sitio_id)
            # fav_service devuelve None en caso de exito o un string con mensaje
            if res is None:
                print(f"Añadido favorito: usuario={user_id} sitio={sitio_id}")
            else:
                print(
                    f"Resultado al añadir favorito para {user_id} -> {sitio_id}: {res}"
                )
