"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import Book, Page, User


@docs(tags=["Users"], summary="List users", response_models={HTTPStatus.OK: Page[User]})
async def list_users(_: web.Request) -> web.Response:
    """Return a page of users."""
    page = Page[User](items=[User(id=1, name="John")], total=1)
    return web.json_response(text=page.model_dump_json())


@docs(tags=["Books"], summary="List books", response_models={HTTPStatus.OK: Page[Book]})
async def list_books(_: web.Request) -> web.Response:
    """Return a page of books."""
    page = Page[Book](items=[Book(isbn="978-0-13-468599-1", title="Python")], total=1)
    return web.json_response(text=page.model_dump_json())
