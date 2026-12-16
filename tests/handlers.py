from functools import partial, wraps
from warnings import deprecated

from aiohttp import web
from aiohttp.typedefs import Handler

from aiohttp_docs import docs
from tests.models import Simple


def make_handler(**doc_params: object) -> Handler:
    @docs(**{"response_models": {200: Simple}, **doc_params})
    async def handler(_: web.Request) -> web.Response:
        return web.Response(text="ok")

    return handler


class Controller:
    @docs(response_models={200: Simple})
    async def get_simple(self, _: web.Request) -> web.Response:
        """Bound method."""
        return web.Response(text="ok")


class SimpleView(web.View):
    @docs(response_models={200: Simple})
    async def get(self) -> web.Response:
        return web.Response(text="ok")

    @docs(response_models={200: Simple})
    async def post(self) -> web.Response:
        return web.Response(text="ok")

    @docs(response_models={200: Simple})
    async def connect(self) -> web.Response:
        return web.Response(text="ok")

    async def delete(self) -> web.Response:
        return web.Response(text="not documented")

    @docs(response_models={200: Simple})
    async def purge(self) -> web.Response:
        return web.Response(text="aiohttp doesn't allow custom methods in views")


async def undocumented_handler(_: web.Request) -> web.Response:
    return web.Response(text="ok")


def log(handler: Handler) -> Handler:
    @wraps(handler)
    async def wrapper(request: web.Request) -> web.Response:
        return await handler(request)

    return wrapper


@deprecated("Use another one")
@docs(summary="Documented", response_models={200: Simple})
async def handler_with_dependency(_: web.Request, *, text: str) -> web.Response:
    """Handler with a dependency."""
    return web.Response(text=text)


@deprecated("Use another one")
async def undocumented_handler_with_dependency(_: web.Request, *, text: str) -> web.Response:
    """Handler with a dependency."""
    return web.Response(text=text)


document = docs(summary="Documented", response_models={200: Simple})

PARTIAL_HANDLERS = {
    "partial": partial(handler_with_dependency, text="ok"),
    "nested partial": partial(partial(handler_with_dependency), text="ok"),
    "decorated partial": log(partial(handler_with_dependency, text="ok")),
    "documented partial": document(partial(undocumented_handler_with_dependency, text="ok")),
    "partial of documented partial": partial(document(partial(undocumented_handler_with_dependency, text="ok"))),
}
