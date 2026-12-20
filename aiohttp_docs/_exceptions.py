"""Exceptions raised while a request is handled."""

from aiohttp import web
from pydantic import ValidationError

from ._enums import HandlerArgument


class InvalidRequestError(web.HTTPBadRequest):
    """Data of a request doesn't match a model, it is raised by `TypedView`.

    It is a ready response with the status 400. Catch it in a middleware to respond in another format.

    Attributes:
        argument: part of the request which is invalid
        validation_error: original error, locations in it are relative to the argument
    """

    def __init__(self, *, argument: HandlerArgument, validation_error: ValidationError, text: str) -> None:
        super().__init__(text=text, content_type="application/json")
        self.argument = argument
        self.validation_error = validation_error
