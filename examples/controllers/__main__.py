"""Bound methods as handlers: dependencies are passed to a controller, and not stored in the app.

Run `uv run -m examples.controllers` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .controller import NotesController


def main() -> None:
    """Run the app."""
    controller = NotesController(notes=["Buy milk"])

    app = web.Application()
    app.add_routes(
        [
            web.get("/notes", controller.list_notes, allow_head=False),
            web.post("/notes", controller.add_note),
        ],
    )

    setup_docs(app, info=Info(title="Controllers", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
