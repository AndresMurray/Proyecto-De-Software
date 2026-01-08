from flask import render_template
from dataclasses import dataclass


@dataclass
class Error:
    code: int
    message: str
    description: str


def not_found(e):
    error = Error(
        code=404,
        message="Not Found",
        description="Lo sentimos, la página que buscas no existe.",
    )
    return render_template("error.html", error=error), 404


def internal_error(e):
    error = Error(
        code=500,
        message="Internal Server Error",
        description="Lo sentimos, ha ocurrido un error en el servidor.",
    )
    return render_template("error.html", error=error), 500


def Unauthorized_error(e):
    error = Error(
        code=401,
        message="Unauthorized",
        description="Lo sentimos, no tienes autorización para acceder a esta página.",
    )
    return render_template("error.html", error=error), 401
