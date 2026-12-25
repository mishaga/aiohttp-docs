import inspect
from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Unpack

from ._constants import DOCS_ATTR_NAME
from ._doc_models import ApiEndpoint
from ._doc_validators import validate_doc_params

type DecoratedFunc[**P, R] = Callable[P, Awaitable[R]]


def docs[**P, R](**doc_params: Unpack[ApiEndpoint]) -> Callable[[DecoratedFunc[P, R]], DecoratedFunc[P, R]]:
    validate_doc_params(doc_params)

    def decorator(func: DecoratedFunc[P, R]) -> DecoratedFunc[P, R]:
        if inspect.isclass(func):
            # a decorated view would be a function for aiohttp, documented with all methods, whatever it handles
            msg = f"@docs() is for handlers, decorate methods of {func.__qualname__} instead of the class"
            raise TypeError(msg)

        setattr(func, DOCS_ATTR_NAME, doc_params)

        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            return await func(*args, **kwargs)

        return wrapper

    return decorator
