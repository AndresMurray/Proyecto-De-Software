from functools import wraps
from flask import session, redirect, url_for, flash
from src.core import usuarios as usuarios_core


def system_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_email = session.get("user")
        usuario = usuarios_core.get_by_email(user_email)
        if not usuario or not getattr(usuario, "system_admin", False):
            flash("Acceso restringido solo para System Admin.", "danger")
            return redirect(url_for("home.home"))
        return f(*args, **kwargs)

    return decorated_function
