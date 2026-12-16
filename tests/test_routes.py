from functools import partial

import pytest
from aiohttp import web
from aiohttp.typedefs import Handler

from aiohttp_docs import Response
from aiohttp_docs._constants import PATH_ITEM_METHODS
from tests.handlers import PARTIAL_HANDLERS, Controller, SimpleView, make_handler, undocumented_handler
from tests.models import Cat
from tests.spec_loader import SpecLoader


async def test_bound_method_handler(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", Controller().get_simple, allow_head=False))

    assert spec["paths"]["/"]["get"]["description"] == "Bound method."


async def test_class_based_view(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.view("/", SimpleView))

    path_item = spec["paths"]["/"]
    assert set(path_item) == {"get", "post", "additionalOperations"}
    assert set(path_item["additionalOperations"]) == {"CONNECT"}


async def test_class_based_view_on_single_method(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", SimpleView, allow_head=False))

    assert set(spec["paths"]["/"]) == {"get"}


async def test_any_method_route(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.route("*", "/", make_handler()))

    assert set(spec["paths"]["/"]) == {method.lower() for method in PATH_ITEM_METHODS}


async def test_any_method_route_after_specific_ones(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.get("/", make_handler(summary="Specific"), allow_head=False),
        web.post("/", undocumented_handler),
        web.route("*", "/", make_handler(summary="Any")),
    )

    path_item = spec["paths"]["/"]
    assert set(path_item) == {method.lower() for method in PATH_ITEM_METHODS} - {"post"}
    assert path_item["get"]["summary"] == "Specific"
    assert path_item["put"]["summary"] == "Any"


async def test_class_based_view_after_specific_route(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(summary="Specific"), allow_head=False), web.view("/", SimpleView))

    path_item = spec["paths"]["/"]
    assert set(path_item) == {"get", "post", "additionalOperations"}
    assert path_item["get"]["summary"] == "Specific"


async def test_first_of_the_same_paths_is_documented(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.delete(r"/{id:\d+}", make_handler(summary="First", operation_id="deleteItem")),
        web.delete("/{id}", make_handler(summary="Second", operation_id="deleteItem", body_model=Cat)),
        web.put("/{id}", make_handler(summary="Another method")),
    )

    path_item = spec["paths"]["/{id}"]
    assert path_item["delete"]["summary"] == "First"
    assert path_item["put"]["summary"] == "Another method"
    assert set(spec["components"]["schemas"]) == {"Simple"}


async def test_custom_method_of_class_based_view(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.route("PURGE", "/", SimpleView))

    assert spec["paths"] == {}


async def test_custom_method(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.route("PURGE", "/", make_handler()), web.route("LINK", "/", make_handler()))

    assert set(spec["paths"]["/"]["additionalOperations"]) == {"PURGE", "LINK"}


async def test_responses_without_model_and_with_custom_status(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.delete("/", make_handler(response_models={204: Response(description="Deleted"), 404: Response(), 499: {}})),
    )

    assert spec["paths"]["/"]["delete"]["responses"] == {
        "204": {"description": "Deleted"},
        "404": {"description": "Not Found"},
        "499": {"description": "HTTP 499"},
    }


@pytest.mark.parametrize("handler", PARTIAL_HANDLERS.values(), ids=PARTIAL_HANDLERS)
async def test_partial_handler(load_spec: SpecLoader, handler: Handler) -> None:
    spec = await load_spec(web.get("/", handler, allow_head=False))

    operation = spec["paths"]["/"]["get"]
    assert operation["summary"] == "Documented"
    assert operation["description"] == "Handler with a dependency."
    assert operation["deprecated"] is True


async def test_partial_handler_without_docs(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", partial(undocumented_handler)))

    assert spec["paths"] == {}


async def test_partial_handler_without_docstring(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.post("/", partial(make_handler())))

    assert "description" not in spec["paths"]["/"]["post"]
