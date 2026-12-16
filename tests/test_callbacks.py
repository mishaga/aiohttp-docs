import re
from http import HTTPMethod
from typing import Any

import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import (
    ApiEndpoint,
    Callback,
    Components,
    Info,
    Link,
    Reference,
    Response,
    SecurityScheme,
    SecuritySchemeType,
    Webhook,
    setup_docs,
)
from tests.handlers import make_handler
from tests.models import Cat, Dog, Simple
from tests.spec_loader import SpecLoader

URL = "{$request.body#/url}"
CALLBACK_REF = Reference(ref="#/components/callbacks/Paid")


def get_body(schema: str) -> dict[str, Any]:
    return {
        "required": True,
        "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{schema}"}}},
    }


def make_callback(**fields: Any) -> Callback:  # noqa: ANN401
    return Callback(url=URL, endpoint=ApiEndpoint(**fields))


async def test_callbacks(load_spec: SpecLoader) -> None:
    nested = make_callback(body_model=Dog)
    callback = make_callback(
        summary="Order is paid",
        body_model=Cat,
        response_models={204: Response(description="Received")},
        callbacks={"nested": nested},
    )
    spec = await load_spec(
        web.post("/", make_handler(callbacks={"paid": callback, "common": CALLBACK_REF})),
        components=Components(callbacks={"Paid": make_callback(response_models={200: Simple})}),
    )

    assert spec["paths"]["/"]["post"]["callbacks"] == {
        "paid": {
            URL: {
                "post": {
                    "summary": "Order is paid",
                    "requestBody": get_body("Cat"),
                    "responses": {"204": {"description": "Received"}},
                    "callbacks": {"nested": {URL: {"post": {"requestBody": get_body("Dog")}}}},
                },
            },
        },
        "common": {"$ref": "#/components/callbacks/Paid"},
    }
    content = {"application/json": {"schema": {"$ref": "#/components/schemas/Simple"}}}
    assert spec["components"]["callbacks"] == {
        "Paid": {URL: {"post": {"responses": {"200": {"description": "OK", "content": content}}}}},
    }
    assert set(spec["components"]["schemas"]) == {"Cat", "Dog", "Simple"}


async def test_webhooks(load_spec: SpecLoader) -> None:
    created = ApiEndpoint(tags=["Users"], body_model=Cat, security=[], operation_id="userCreated")
    webhooks = [
        Webhook(name="userCreated", endpoint=created),
        Webhook(name="userCreated", method=HTTPMethod.PUT, endpoint=ApiEndpoint(deprecated=True)),
        Webhook(name="userCreated", method="notify", endpoint=ApiEndpoint()),
        Webhook(name="userDeleted", endpoint=ApiEndpoint(callbacks={"paid": make_callback(body_model=Dog)})),
    ]
    spec = await load_spec(webhooks=webhooks)

    assert spec["paths"] == {}
    assert spec["webhooks"] == {
        "userCreated": {
            "post": {"tags": ["Users"], "operationId": "userCreated", "requestBody": get_body("Cat"), "security": []},
            "put": {"deprecated": True},
            "additionalOperations": {"NOTIFY": {}},
        },
        "userDeleted": {"post": {"callbacks": {"paid": {URL: {"post": {"requestBody": get_body("Dog")}}}}}},
    }
    assert set(spec["components"]["schemas"]) == {"Cat", "Dog"}


@pytest.mark.parametrize("webhooks", [None, []])
async def test_no_webhooks(load_spec: SpecLoader, webhooks: list[Webhook] | None) -> None:
    assert "webhooks" not in await load_spec(webhooks=webhooks)


INVALID_ENDPOINTS = [
    (ApiEndpoint(security=[{"Bearer": []}]), "Undefined security schemes: {source}: Bearer"),
    (
        ApiEndpoint(response_models={404: Reference(ref="#/components/responses/No")}),
        "Undefined components: {source}: #/components/responses/No",
    ),
    (
        ApiEndpoint(response_models={200: Response(links={"Next": Link(operation_id="no")})}),
        "Links to undefined operations: {source}: no",
    ),
    (ApiEndpoint(callbacks={"paid": CALLBACK_REF}), "Undefined components: {source}: #/components/callbacks/Paid"),
]


@pytest.mark.parametrize(("endpoint", "error"), INVALID_ENDPOINTS)
@pytest.mark.parametrize(
    ("place", "source"),
    [
        ("webhook", "POST webhook `paid`"),
        ("callback", f"POST {URL} (callback `paid` of PUT /)"),
        ("component", f"POST {URL} (#/components/callbacks/Common)"),
    ],
)
async def test_invalid_endpoint(endpoint: ApiEndpoint, error: str, place: str, source: str) -> None:
    app = web.Application()
    callback = Callback(url=URL, endpoint=endpoint)
    if place == "callback":
        app.router.add_put("/", make_handler(callbacks={"paid": callback}))
    setup_docs(
        app,
        info=Info(title="Test", version="1"),
        webhooks=[Webhook(name="paid", endpoint=endpoint)] if place == "webhook" else None,
        components=Components(callbacks={"Common": callback}) if place == "component" else None,
    )

    with pytest.raises(ValueError, match=re.escape(error.format(source=source))):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize(
    "endpoint",
    [
        {"sumary": "Typo"},
        {"response_models": {200: {"desc": "Typo"}}},
        {"body_model": "Simple"},
        {"callbacks": {"nested": {"url": URL, "endpoint": {"sumary": "Typo"}}}},
    ],
)
def test_invalid_fields(endpoint: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Webhook(name="paid", endpoint=endpoint)

    with pytest.raises(ValidationError):
        Callback(url=URL, endpoint=endpoint)


async def test_duplicated_webhooks() -> None:
    app = web.Application()
    webhooks = [Webhook(name="paid", method=method, endpoint=ApiEndpoint()) for method in ("POST", "PUT", "post")]
    setup_docs(app, info=Info(title="Test", version="1"), webhooks=webhooks)

    with pytest.raises(ValueError, match=r"Duplicated webhooks: POST paid$"):
        await web.AppRunner(app).setup()


async def test_global_security(load_spec: SpecLoader) -> None:
    callbacks = {"public": make_callback(security=[]), "inherited": make_callback()}
    spec = await load_spec(
        web.post("/", make_handler(callbacks=callbacks)),
        security_schemes={"Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer")},
        security=[{"Bearer": []}],
    )

    assert spec["security"] == [{"Bearer": []}]
    assert spec["paths"]["/"]["post"]["callbacks"] == {
        "public": {URL: {"post": {"security": []}}},
        "inherited": {URL: {"post": {}}},
    }
