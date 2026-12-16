"""Controller."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs

from .models import Note, NotesResponse


class NotesController:
    """Handlers which share a state."""

    def __init__(self, notes: list[str]) -> None:
        """Save dependencies."""
        self._notes = notes

    @docs(tags=["Notes"], summary="List notes", response_models={HTTPStatus.OK: NotesResponse})
    async def list_notes(self, _: web.Request) -> web.Response:
        """Return all notes."""
        return web.json_response(text=NotesResponse(notes=self._notes).model_dump_json())

    @docs(
        tags=["Notes"],
        summary="Add a note",
        body_model=Note,
        response_models={HTTPStatus.CREATED: Response(model=Note, description="Note added")},
    )
    async def add_note(self, request: web.Request) -> web.Response:
        """Add a note, it will be returned by `GET /notes`."""
        note = Note.model_validate_json(await request.read())
        self._notes.append(note.text)
        return web.json_response(text=note.model_dump_json(), status=HTTPStatus.CREATED)
