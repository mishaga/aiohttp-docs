"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs

from .constants import BOOK_BODY, LANGUAGE, NOT_FOUND, TOTAL_COUNT
from .models import Book, BookBody, BookPath, Books, ErrorResponse


@docs(
    tags=["Books"],
    summary="List books",
    parameters=[LANGUAGE],
    response_models={HTTPStatus.OK: Response(model=Books, headers={"X-Total-Count": TOTAL_COUNT})},
)
async def list_books(_: web.Request) -> web.Response:
    """Return all books."""
    books = Books([Book(id=1, title="Dune")])
    return web.json_response(text=books.model_dump_json(), headers={"X-Total-Count": str(len(books.root))})


@docs(
    tags=["Books"],
    summary="Create a book",
    body_model=BOOK_BODY,
    response_models={HTTPStatus.CREATED: Book},
)
async def create_book(request: web.Request) -> web.Response:
    """Create a book."""
    body = BookBody.model_validate_json(await request.read())
    return web.json_response(text=Book(id=2, title=body.title).model_dump_json(), status=HTTPStatus.CREATED)


@docs(
    tags=["Books"],
    summary="Get a book",
    path_model=BookPath,
    parameters=[LANGUAGE],
    response_models={HTTPStatus.OK: Book, HTTPStatus.NOT_FOUND: NOT_FOUND},
)
async def get_book(request: web.Request) -> web.Response:
    """Return a book."""
    path = BookPath.model_validate(dict(request.match_info))
    if path.book_id != 1:
        error = ErrorResponse(error_message="Book not found")
        return web.json_response(text=error.model_dump_json(), status=HTTPStatus.NOT_FOUND)
    return web.json_response(text=Book(id=1, title="Dune").model_dump_json())


@docs(
    tags=["Books"],
    summary="Update a book",
    path_model=BookPath,
    body_model=BOOK_BODY,
    response_models={HTTPStatus.OK: Book, HTTPStatus.NOT_FOUND: NOT_FOUND},
)
async def update_book(request: web.Request) -> web.Response:
    """Update a book."""
    path = BookPath.model_validate(dict(request.match_info))
    body = BookBody.model_validate_json(await request.read())
    if path.book_id != 1:
        error = ErrorResponse(error_message="Book not found")
        return web.json_response(text=error.model_dump_json(), status=HTTPStatus.NOT_FOUND)
    return web.json_response(text=Book(id=path.book_id, title=body.title).model_dump_json())
