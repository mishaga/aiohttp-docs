from collections.abc import Generator
from http import HTTPStatus
from typing import Any, ClassVar

from aiohttp import hdrs, web
from pydantic import BaseModel

from ._doc_models import Responses
from ._enums import HandlerArgument
from ._error_models import ValidationErrorResponse
from ._handler_helpers import get_argument_models
from ._request_helpers import parse_argument


class TypedView(web.View):
    """Class-based view, whose methods take Pydantic models and return them.

    A method gets only the arguments it declares: `path`, `query`, `header`, `cookie`, `body` (JSON).
    If the data is invalid, the method is not called, and the response is 400 Bad Request.
    A body is read only if `Content-Type` of the request is JSON, otherwise the response is 415 Unsupported Media Type.
    A returned model is serialized to JSON. To set a status return a tuple: `return model, HTTPStatus.CREATED`.
    To set headers, or to return something else, return `web.Response`.

    Methods are documented by their annotations, use `@docs()` to add what the annotations don't describe.
    """

    _argument_models: ClassVar[dict[str, dict[HandlerArgument, type[BaseModel]]]] = {}

    def __init_subclass__(cls, **kwargs: Any) -> None:  # noqa: ANN401
        """Inspect handlers once, so mistakes in their arguments are found on import."""
        super().__init_subclass__(**kwargs)
        cls._argument_models = {
            method: get_argument_models(handler)
            for method in sorted(hdrs.METH_ALL)
            if callable(handler := getattr(cls, method.lower(), None))
        }

    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        """Return documentation of responses to invalid requests, it is added to all methods which have arguments.

        Override it if a middleware changes these responses. An empty dict removes them from the documentation.
        It doesn't affect the responses themselves.
        """
        return {HTTPStatus.BAD_REQUEST: ValidationErrorResponse}

    async def check_access(self) -> None:
        """Raise an exception if the request must be rejected, by default all requests are allowed.

        It is called before data of the request is read and validated, so strangers don't get validation errors.
        It isn't called for methods which the view doesn't have, the response to them is 405 Method Not Allowed.
        """

    def __await__(self) -> Generator[Any, None, web.StreamResponse]:
        """Handle the request."""
        return self._handle().__await__()

    async def _handle(self) -> web.StreamResponse:
        method = self.request.method
        if method not in self._argument_models:
            raise web.HTTPMethodNotAllowed(method, self._argument_models)

        await self.check_access()

        arguments = {
            argument.value: await parse_argument(self.request, argument, model_class)
            for argument, model_class in self._argument_models[method].items()
        }
        handler = getattr(self, method.lower())
        result = await handler(**arguments)

        if isinstance(result, web.StreamResponse):
            return result

        match result:
            case BaseModel() as model:
                status = HTTPStatus.OK
            case tuple((BaseModel() as model, int() as status)):
                pass
            case _:
                msg = (
                    f"{handler.__qualname__}() must return a Pydantic model, a tuple of a model and a status, "
                    f"or a web.Response, not {type(result).__name__}"
                )
                raise TypeError(msg)

        # aliases are used in the documentation of responses too
        return web.json_response(text=model.model_dump_json(by_alias=True), status=status)
