"""`TypedView` with dependency injection."""

try:
    from aiohttp_di import InjectableView
except ModuleNotFoundError as e:
    if e.name != "aiohttp_di":
        raise
    msg = "aiohttp_docs.di requires aiohttp-di, install it with `pip install aiohttp-docs[di]`"
    raise ModuleNotFoundError(msg, name=e.name) from e

from aiohttp_docs import TypedView


class InjectableTypedView(InjectableView, TypedView):
    """`TypedView` whose `__init__` parameters after the request are injected by aiohttp-di.

        class UserView(InjectableTypedView):
            def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
                super().__init__(request)
                self.__users_repository = users_repository

            async def get(self, path: UserPath) -> User:
                return await self.__users_repository.get(path.user_id)

    Dependencies are provided with `aiohttp_di.provide()`, and `aiohttp_di.validate_views()` checks these views too.
    """
