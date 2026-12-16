"""All features at once.

Run `uv run -m examples.comprehensive` and open:
- http://localhost:8080/api/docs — all endpoints
- http://localhost:8080/admin/api/docs — only endpoints of the admin subapp

Run `ENVIRONMENT=PRODUCTION uv run -m examples.comprehensive` to switch the documentation off
"""

import os
from datetime import UTC, datetime

from aiohttp import web

from aiohttp_docs import Info, SwaggerLayout, setup_docs

from .constants import COMPONENTS, EXTERNAL_DOCS, INFO, SECURITY, SECURITY_SCHEMES, SERVERS, TAGS, WEBHOOKS
from .enums import OrderStatus
from .handlers.birthdays import birthdays_list
from .handlers.items import ItemView, category_tree
from .handlers.legacy import legacy_list_users, legacy_user_orders
from .handlers.orders import OrdersController
from .handlers.payments import create_payment
from .handlers.system import admin_purge_cache, admin_stats, echo, ping
from .handlers.users import create_user, list_users, user_info
from .middlewares import validation_errors
from .models.orders import Order


def main() -> None:
    """Main function."""
    docs_enabled = os.getenv("ENVIRONMENT") != "PRODUCTION"
    orders = OrdersController(
        orders=[
            Order(id=1, created_at=datetime.now(tz=UTC), amount=9.99, status=OrderStatus.PAID, items_count=1),
            Order(id=2, created_at=datetime(2025, 6, 15, tzinfo=UTC), amount=5, status=OrderStatus.SENT, items_count=2),
        ],
    )

    admin = web.Application()
    admin.add_routes(
        [
            web.get("/stats", admin_stats, allow_head=False),
            web.route("PURGE", "/cache", admin_purge_cache),
        ],
    )
    setup_docs(
        app=admin,
        info=Info(title="Example admin API", version="0.1.0"),
        security_schemes=SECURITY_SCHEMES,
        layout=SwaggerLayout.STANDALONE,
        enabled=docs_enabled,
    )

    app = web.Application(middlewares=[validation_errors])
    app.add_routes(
        [
            web.get("/birthdays", birthdays_list, allow_head=False),
            web.get("/users", list_users, allow_head=False),
            web.post("/users", create_user),
            web.get("/user/{id}", user_info, allow_head=False),
            web.get("/user/{id}/orders", orders.list_orders, allow_head=False),
            web.route("QUERY", "/orders", orders.search_orders),
            web.view("/items/{item_id}", ItemView),
            web.get("/categories", category_tree, allow_head=False),
            web.post("/payments", create_payment),
            web.get("/legacy/users", legacy_list_users, allow_head=False),
            web.get("/legacy/orders", legacy_user_orders, allow_head=False),
            web.route("*", "/echo", echo),
            web.get("/ping", ping),
        ],
    )
    app.add_subapp("/admin", admin)
    setup_docs(
        app=app,
        info=INFO,
        servers=SERVERS,
        security_schemes=SECURITY_SCHEMES,
        security=SECURITY,
        tags=TAGS,
        external_docs=EXTERNAL_DOCS,
        components=COMPONENTS,
        webhooks=WEBHOOKS,
        spec_url_path="/api/openapi.json",
        swagger_url_path="/api/docs",
        static_url_path="/static/swagger",
        layout=SwaggerLayout.BASE,
        enabled=docs_enabled,
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
