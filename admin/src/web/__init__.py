import os
from flask import Flask
from flask import render_template
from flask import session
from flask_session import Session
from src.web.handlers import error
from src.web.controllers.auth import auth_blueprint
from src.web.helpers import auth_helper
from datetime import timedelta
from src.core.extensions import bcrypt, oauth
from src.web.controllers.feature_flags import feature_flags_bp
from authlib.integrations.flask_client import OAuth

from src.web.config import config
from src.core import database

from src.web.controllers.sitios import sitios_bp
from src.web.controllers.home import home_bp
from src.web.controllers.tags import tags_bp
from src.web.controllers.reseñas import resenas_bp

# preguntar tema del static_folder cambiando de S.O

from src.web.controllers.usuarios import usuarios_bp
from src.web.controllers.historial_sitios import historiales_sitios_bp

from src.web.storage import storage

from src.api import init_api
from werkzeug.exceptions import HTTPException
from src.api.helpers.helpers import handle_http_exception, handle_generic_exception, handle_validation_error
from flask_cors import CORS

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    CORS(app,resources=r"/api/*", supports_credentials=True)
    app.config.from_object(config[env])
    database.init_db(app)
    with app.app_context():
        import src.core.models

        database.Base.metadata.create_all(bind=database.db.engine)

    app.register_blueprint(sitios_bp)
    app.register_blueprint(home_bp)
    # Secret key necesaria para la sesión / flash. Usar variable de entorno en producción.
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    app.register_blueprint(feature_flags_bp)
    app.config.update(
        SESSION_COOKIE_SAMESITE="None",
        SESSION_COOKIE_SECURE=True,  # False por ahora, en producción debería ser True si se usa HTTPS
        SESSION_TYPE="filesystem",
        SESSION_PERMANENT=True,
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        SESSION_COOKIE_HTTPONLY=True,
    )

    Session(app)

    CONF_URL = 'https://accounts.google.com/.well-known/openid-configuration'
    oauth.init_app(app)   # inicializa el objeto oauth con la app

    # Registrar provider (puedes mantener la misma configuración)
    oauth.register(
        name='google',
        server_metadata_url=CONF_URL,
        client_kwargs={'scope': 'openid email profile'}
    )
    storage.init_app(app)

     # registrar blueprint de autenticación

    app.register_blueprint(auth_blueprint)
    app.register_blueprint(historiales_sitios_bp)
    app.register_blueprint(resenas_bp)

    bcrypt.init_app(app)
    init_api(app)
    # La ruta '/' ahora la maneja el blueprint home_bp
    app.register_error_handler(HTTPException, handle_http_exception)
    app.register_error_handler(Exception, handle_generic_exception)
    from marshmallow import ValidationError
    app.register_error_handler(ValidationError, handle_validation_error)
    # estas líneas indican que cuando se produzca un error 404, 500 o 401, se llamará a las funciones not_found, internal_error y Unauthorized_error respectivamente, que están definidas en el módulo error.
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(500, error.internal_error)
    app.register_error_handler(401, error.Unauthorized_error)

    # registrar blueprint de usuarios (módulo privado, solo admin)
    app.register_blueprint(usuarios_bp, url_prefix="/usuarios")

    # registrar blueprint de tags
    app.register_blueprint(tags_bp, url_prefix="/tags")
    # registrar API de reseñas (JSON)
    # Agrego a jinja el helper para usar en las vistas
    app.jinja_env.globals.update(is_authenticated=auth_helper.is_authenticated)
    app.jinja_env.globals.update(has_current_user_role=auth_helper.has_role)
    app.jinja_env.globals.update(get_current_user_email=auth_helper.get_user_email)
    app.jinja_env.globals.update(get_current_user_role=auth_helper.get_user_role)
    app.jinja_env.globals.update(has_permission=auth_helper.has_permission)
    app.jinja_env.globals.update(is_system_admin=auth_helper.is_system_admin)
    app.jinja_env.globals.update(has_sitios_access=auth_helper.has_sitios_access)
    
    # Register centralized JSON error handlers so API and web routes return JSON errors
    # - HTTPException will include BadRequest, NotFound, UnsupportedMediaType, etc.
    # - Generic Exception handler provides a 500 JSON response
    
    # Marshmallow validation errors as JSON

    
    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()

    @app.cli.command("seed-db")
    def create_db():
        database.seed_db()

    return app
