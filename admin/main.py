from src.web import create_app
from oauthlib.oauth2 import WebApplicationClient

if __name__ == "__main__":
    # Cambiar a "development_remote_minio" para probar Minio remoto localmente
    # Volver a usar create_app() (sin parámetro) para desarrollo normal
    # app = create_app(env="development_remote_minio")
    app = create_app()
    client = WebApplicationClient(app.config["GOOGLE_CLIENT_ID"])
    app.run(debug=True, ssl_context="adhoc")
    # app.run(debug=True)
