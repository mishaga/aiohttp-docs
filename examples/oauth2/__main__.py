"""OAuth2: all flows and scopes of individual endpoints.

For the `implicit` and `authorization_code` flows allow this redirect URL in your OAuth2 provider:
http://localhost:8080/static/swagger/oauth2-redirect.html

Run `uv run -m examples.oauth2` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, SecurityScheme, SecuritySchemeType, setup_docs

from .constants import OAUTH_FLOWS
from .handlers import create_user, get_user


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/user", get_user, allow_head=False)
    app.router.add_post("/user", create_user)

    setup_docs(
        app,
        info=Info(title="OAuth2", version="0.1.0"),
        security_schemes={
            "OAuth2": SecurityScheme(
                type=SecuritySchemeType.OAUTH2,
                flows=OAUTH_FLOWS,
                oauth2_metadata_url="https://auth.example.com/.well-known/oauth-authorization-server",
            ),
        },
        security=[{"OAuth2": ["users:read"]}],
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
