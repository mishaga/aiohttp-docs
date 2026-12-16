"""Nested apps: common documentation for the whole app, and separate documentation for one subapp.

Run `uv run -m examples.subapps` and open:
- http://localhost:8080/api/docs — all endpoints
- http://localhost:8080/admin/api/docs — only endpoints of the admin subapp
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import admin_stats, shop_info


def main() -> None:
    """Run the app."""
    admin = web.Application()
    admin.router.add_get("/stats", admin_stats, allow_head=False)
    setup_docs(admin, info=Info(title="Admin API", version="0.1.0"))

    app = web.Application()
    app.router.add_get("/info", shop_info, allow_head=False)
    app.add_subapp("/admin", admin)
    setup_docs(app, info=Info(title="Shop API", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
