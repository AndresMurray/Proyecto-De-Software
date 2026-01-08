from src.core.roles import services


def run():
    roles_iniciales = ["admin", "editor", "usuario publico", "no asignado", "moderador"]
    for r in roles_iniciales:
        rol_creado = services.create(r)
        print(rol_creado)
