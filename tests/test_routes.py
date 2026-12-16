from aiohttp import web

from aiohttp_docs import Response
from aiohttp_docs._constants import PATH_ITEM_METHODS
from tests.handlers import Controller, SimpleView, make_handler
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
