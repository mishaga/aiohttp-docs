"""One model in a request and in a response.

If its schemas differ, the model appears in the documentation twice: as `Rectangle-Input` and `Rectangle-Output`.
`Color` is the same in both, so it appears once.

Run `uv run -m examples.input_and_output_schemas` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import create_rectangle


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_post("/rectangles", create_rectangle)

    setup_docs(app, info=Info(title="Input and output schemas", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
