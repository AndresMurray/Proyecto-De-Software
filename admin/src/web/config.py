from os import environ
import os


class Config:
    Testing = False
    SECRET_KEY = "secret_key"
    SESSION_TYPE = "filesystem"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "pool_recycle": 60,
        "pool_pre_ping": True,
    }
    CORS_ORIGINS = [ "*" ]
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID') or '908723168963-d9aq77esk6jivg4e1o5rtfl8duptvmue.apps.googleusercontent.com'
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET') or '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'
    FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://127.0.0.1:5173')


class ProductionConfig(Config):
    SECRET_KEY = environ.get("SECRET_KEY") 
    MINIO_SERVER = environ.get("MINIO_URL")
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY_ID")  # Nombre exacto de Vault
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_ACCESS_KEY")  # Nombre exacto de Vault
    MINIO_SECURE = True
    MINIO_BUCKET = "grupo12" 
    
    SQLALCHEMY_ENGINES = {"default": environ.get("DATABASE_URL")}
    CORS_ORIGINS = [
        "https://admin-grupo12.proyecto2025.linti.unlp.edu.ar/"
    ]
class DevelopmentConfig(Config):

    MINIO_SERVER = "localhost:9000"
    MINIO_ACCESS_KEY = "minioadmin"
    MINIO_SECRET_KEY = "minioadminpassword"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo12"

    SECRET_KEY = "your_development_config_key"

    DB_USER = "postgres"
    DB_PASSWORD = "admin"
    DB_HOST = "localhost"
    DB_PORT = "5432"
    DB_NAME = "grupo12"
    DB_SCHEME = "postgresql+psycopg2"
    SQLALCHEMY_ENGINES = {
        "default": f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    } 

class DevelopmentRemoteMinioConfig(Config):
    """
    Configuración para development usando Minio REMOTO (para pruebas locales antes de deploy).
    Para usar esta config, cambia FLASK_ENV o el config en main.py temporalmente.
    """
    # Minio REMOTO
    MINIO_SERVER = "minio.proyecto2025.linti.unlp.edu.ar"
    MINIO_ACCESS_KEY = environ.get("access_key_id")  # Nombre exacto de Vault
    MINIO_SECRET_KEY = environ.get("secret_access_key")  # Nombre exacto de Vault
    MINIO_SECURE = True
    MINIO_BUCKET = "grupo12"

    # Base de datos LOCAL
    SECRET_KEY = "your_development_config_key"
    DB_USER = "postgres"
    DB_PASSWORD = "admin"
    DB_HOST = "localhost"
    DB_PORT = "5432"
    DB_NAME = "grupo12"
    DB_SCHEME = "postgresql+psycopg2"
    SQLALCHEMY_ENGINES = {
        "default": f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }


"""
class DevelopmentConfig(Config):
    SECRET_KEY = "your_development_config_key"

    # Tomamos la URL de Neon desde la variable de entorno DATABASE_URL
    # Si no existe, usamos el string directamente como fallback
    SQLALCHEMY_ENGINES = {
        "default": environ.get(
            "DATABASE_URL",
            "postgresql+psycopg2://neondb_owner:npg_VcBo4ACyn1Kr@ep-twilight-king-ad111v2w-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require",
        )
    }
"""


class TestingConfig(Config):
    Testing = True


config = {
    "development": DevelopmentConfig,
    "development_remote_minio": DevelopmentRemoteMinioConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
