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
