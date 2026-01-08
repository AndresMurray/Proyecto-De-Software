from flask_restful import Api
import json
from flask import make_response
from src.api.resenias import (
    SiteReseniaListResource,
    SiteReseniaResource,
    UserReviewCheckResource,
)
from src.api.sites import (
    ImagesResource,
    SitesListResource,
    SiteResource,
    SitesSearchAnyResource,
    SitesAdvancedSearchResource,
    SiteCoverImageResource,
)
from src.api.auth import (
    AuthCallbackResource,
    AuthResource,
    AuthLogoutResource,
    GoogleLoginResource,
)
from src.api.favourites import FavouritesListResource, FavouriteResource
from src.api.profile import ProfileResource
from src.api.resenias import UserReviewCheckResource, UserReseniaListResource
from src.api.feature_flags import PortalMaintenanceModeResource, ReviewsEnabledResource


def _json_with_charset(data, code, headers=None):
    """
    Serializa un objeto Python a JSON y genera una respuesta Flask con el header
    'Content-Type: application/json; charset=utf-8'.

    Args:
        data: El objeto Python a serializar (dict, lista, etc).
        code: Código de estado HTTP para la respuesta.
        headers: Diccionario opcional de headers extra a incluir en la respuesta.

    Returns:
        Una respuesta Flask con el cuerpo en JSON y el header de tipo y charset correcto.
    """
    body = json.dumps(data, ensure_ascii=False)
    resp = make_response(body, code)
    resp.headers.extend(headers or {})
    resp.headers["Content-Type"] = "application/json; charset=utf-8"
    return resp


def init_api(app):
    api = Api(app)
    # Force responses to include charset
    api.representations["application/json"] = (
        lambda data, code, headers=None: _json_with_charset(data, code, headers)
    )

    api.add_resource(SiteReseniaListResource, "/api/sites/<int:site_id>/reviews")
    api.add_resource(
        SiteReseniaResource, "/api/sites/<int:site_id>/reviews/<int:review_id>"
    )
    api.add_resource(UserReviewCheckResource, "/api/sites/<int:site_id>/reviews/check")
    api.add_resource(SitesListResource, "/api/sites")
    api.add_resource(SitesSearchAnyResource, "/api/sites/search_any")
    api.add_resource(SiteResource, "/api/sites/<int:site_id>")
    api.add_resource(FavouritesListResource, "/api/me/favourites")
    api.add_resource(FavouriteResource, "/api/<int:site_id>/favourite")
    api.add_resource(ProfileResource, "/api/profile/me")
    api.add_resource(AuthResource, "/api/auth")
    api.add_resource(AuthLogoutResource, "/api/logout")
    api.add_resource(SitesAdvancedSearchResource, "/api/sites/advanced_search")
    api.add_resource(UserReseniaListResource, "/api/profile/me/resenas")
    api.add_resource(GoogleLoginResource, "/auth/login")
    api.add_resource(
        AuthCallbackResource, "/auth/login/callback", endpoint="auth_callback"
    )
    api.add_resource(ImagesResource, "/api/images/<int:site_id>")
    api.add_resource(SiteCoverImageResource, "/api/image/<int:site_id>")
    
    # Feature flags endpoints
    api.add_resource(PortalMaintenanceModeResource, "/api/feature-flags/portal_maintenance_mode")
    api.add_resource(ReviewsEnabledResource, "/api/feature-flags/reviews_enabled")
