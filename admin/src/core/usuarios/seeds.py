from src.core import usuarios


def run():
    usuarios_iniciales = [
        {
            "email": "systemadmin@ejemplo.com",
            "nombre": "System",
            "apellido": "Admin",
            "password": "sysadmin123",
            "activo": True,
            "rol": "admin",
            "system_admin": True,
        },
        {
            "email": "admin@ejemplo.com",
            "nombre": "Admin",
            "apellido": "Principal",
            "password": "admin123",
            "activo": True,
            "rol": "admin",
            "system_admin": False,
        },
        {
            "email": "editor@ejemplo.com",
            "nombre": "Editor",
            "apellido": "Contenido",
            "password": "editor123",
            "activo": True,
            "rol": "editor",
            "system_admin": False,
        },
        {
            "email": "usuario@ejemplo.com",
            "nombre": "Usuario",
            "apellido": "Normal",
            "password": "user123",
            "activo": True,
            "rol": "usuario publico",
            "system_admin": False,
        },
        {
            "email": "moderador@ejemplo.com",
            "nombre": "Moderador",
            "apellido": "Contenido",
            "password": "moderador123",
            "activo": True,
            "rol": "moderador",
            "system_admin": False,
        },
    ]

    for usuario_data in usuarios_iniciales:
        pude, text, user = usuarios.create_user(usuario_data)
        print(text)
        print(user)
