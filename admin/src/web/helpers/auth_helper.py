def has_sitios_access():
    """
    Devuelve True si el usuario es admin, editor o system admin.
    """
    if not is_authenticated():
        return False
    return session.get("role") in ["admin", "editor"] or session.get(
        "system_admin", False
    )


from flask import session


def is_authenticated():
    """Devuelve True si el usuario tiene sesión iniciada."""
    return session.get("user") != None


def has_role(role):
    """Devuelve True si el usuario tiene el rol especificado."""
    return is_authenticated() and session.get("role") == role


def has_permission(permiso):
    """Devuelve True si el usuario tiene el permiso especificado."""
    return is_authenticated() and permiso in session.get("permisos", [])


def get_user_email():
    """Devuelve el email del usuario autenticado."""
    return is_authenticated() and session.get("user")


def get_user_id():
    """Devuelve el id del usuario autenticado."""
    return is_authenticated() and session.get("id")


def is_system_admin():
    """
    Devuelve True si el usuario autenticado es System Admin (por flag en sesión).
    """
    return is_authenticated() and session.get("system_admin", False)


def get_user_role():
    """Devuelve el rol del usuario autenticado."""
    return is_authenticated() and session.get("role")
