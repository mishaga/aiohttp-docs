import re
from typing import Any

import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import ApiEndpoint, Components, Info, Link, Reference, Response, Server, Webhook, setup_docs
from tests.handlers import make_handler
from tests.models import Simple
from tests.spec_loader import SpecLoader

PATH = "/users/{user_id}/a~b"
PATH_REF = "#/paths/~1users~1{user_id}~1a~0b"


def make_linked_handler(**links: Link | Reference) -> Any:  # noqa: ANN401
    return make_handler(response_models={201: Response(model=Simple, links=links)})


async def test_links(load_spec: SpecLoader) -> None:
    link = Link(
        operation_id="getUser",
        parameters={"user_id": "$response.body#/id"},
        request_body="$request.body",
        description="The created user",
        server=Server(url="https://example.com"),
    )
    spec = await load_spec(
        web.post("/users", make_linked_handler(User=link, Orders=Reference(ref="#/components/links/Orders"))),
        web.get(PATH, make_handler(operation_id="getUser"), allow_head=False),
        components=Components(
            links={"Orders": Link(operation_id="getUser")},
            responses={"Created": Response(links={"User": Link(operation_id="getUser")})},
        ),
    )

    assert spec["paths"][PATH]["get"]["operationId"] == "getUser"
    assert spec["paths"]["/users"]["post"]["responses"]["201"]["links"] == {
        "User": {
            "operationId": "getUser",
            "parameters": {"user_id": "$response.body#/id"},
            "requestBody": "$request.body",
            "description": "The created user",
            "server": {"url": "https://example.com"},
        },
        "Orders": {"$ref": "#/components/links/Orders"},
    }
    assert spec["components"]["links"] == {"Orders": {"operationId": "getUser"}}
    assert spec["components"]["responses"]["Created"]["links"] == {"User": {"operationId": "getUser"}}


@pytest.mark.parametrize(
    "ref",
    [
        f"{PATH_REF}/get",
        "#/paths/~1users~1%7Buser_id%7D~1a~0b/get",
        f"{PATH_REF}/additionalOperations/PURGE",
        "https://example.com/openapi.json#/paths/~1users/get",
    ],
)
async def test_operation_ref(load_spec: SpecLoader, ref: str) -> None:
    spec = await load_spec(
        web.post("/users", make_linked_handler(User=Link(operation_ref=ref))),
        web.get(PATH, make_handler()),
        web.route("PURGE", PATH, make_handler()),
    )

    assert spec["paths"]["/users"]["post"]["responses"]["201"]["links"] == {"User": {"operationRef": ref}}


@pytest.mark.parametrize("fields", [{}, {"operation_id": "getUser", "operation_ref": f"{PATH_REF}/get"}])
def test_link_requires_one_operation(fields: dict[str, str]) -> None:
    with pytest.raises(ValidationError, match="Link requires either operation_id or operation_ref"):
        Link(**fields)


@pytest.mark.parametrize(
    ("link", "components", "error"),
    [
        (Link(operation_id="getUsre"), None, "POST /users: getUsre. Defined operation IDs: getUser"),
        (Link(operation_ref=f"{PATH_REF}/put"), None, f"POST /users: {PATH_REF}/put."),
        (
            Link(operation_id="getUser"),
            Components(links={"User": Link(operation_id="getUsre")}),
            "#/components/links/User: getUsre.",
        ),
        (
            Link(operation_id="getUser"),
            Components(responses={"User": Response(links={"User": Link(operation_id="getUsre")})}),
            "#/components/responses/User: getUsre.",
        ),
        (
            Reference(ref="#/components/links/User"),
            None,
            "POST /users: #/components/links/User (expected #/components/links/<name>)",
        ),
    ],
)
async def test_undefined_operation(link: Link | Reference, components: Components | None, error: str) -> None:
    app = web.Application()
    app.router.add_post("/users", make_linked_handler(User=link))
    app.router.add_get(PATH, make_handler(operation_id="getUser"))
    setup_docs(app, info=Info(title="Test", version="1"), components=components)

    with pytest.raises(ValueError, match=re.escape(error)):
        await web.AppRunner(app).setup()


async def test_head_has_no_operation_id(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(operation_id="getRoot")))  # HEAD is added by aiohttp

    assert spec["paths"]["/"]["get"]["operationId"] == "getRoot"
    assert "operationId" not in spec["paths"]["/"]["head"]


async def test_duplicated_operation_ids() -> None:
    app = web.Application()
    app.router.add_post("/users", make_handler(operation_id="same"))
    setup_docs(
        app,
        info=Info(title="Test", version="1"),
        webhooks=[Webhook(name="created", endpoint=ApiEndpoint(operation_id="same"))],
    )

    with pytest.raises(ValueError, match=r"Duplicated operation IDs: same \(POST /users, POST webhook `created`\)"):
        await web.AppRunner(app).setup()
