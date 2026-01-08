from src.core.rol_permisos import services

def run():
    permisos_iniciales = [
        "user_index",
        "user_new",
        "user_destroy",
        "user_update",
        "user_blocked",
        "user_show",
        "user_permission",
        "sites_index",
        "sites_new",
        "sites_destroy",
        "sites_update",
        "sites_show",
        "sites_history",
        "sites_export",
        "tags_index",
        "tags_new",
        "tags_destroy",
        "tags_update",
        "review_index",
        "review_destroy",
        "review_approve",
        "review_reject",
        "review_show",
    ]
    for p in permisos_iniciales:
        permiso = services.create(p)
        print(permiso)
