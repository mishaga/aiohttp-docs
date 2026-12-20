"""Views for tests of `TypedView`."""

from http import HTTPStatus
from typing import Literal

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Reference, Response, Responses, TypedView, docs
from tests.models import Simple
from tests.typed_view_models import (
    Aliased,
    Created,
    CustomError,
    Echo,
    FilterQuery,
    Result,
    UserBodies,
    UserBody,
    UserCookie,
    UserHeader,
    UserPath,
    UserQuery,
)


class EchoView(TypedView):
    async def get(self, query: UserQuery) -> Echo:
        return Echo(query=query)

    async def post(self, body: UserBody, *, cookie: UserCookie, header: UserHeader, path: UserPath) -> Echo:
        return Echo(path=path, header=header, cookie=cookie, body=body)

    async def put(self, body: UserBodies) -> UserBodies:
        return body

    async def patch(self, header: UserHeader) -> Echo:
        return Echo(header=header)

    async def delete(self) -> web.Response:
        assert self.request.can_read_body  # the body is not read, as the handler doesn't ask for it
        assert self.request._read_bytes is None  # noqa: SLF001
        return web.Response(status=204)


class ChildView(EchoView):
    delete = None

    async def put(self) -> Aliased:
        return Aliased(created_at=1)

    @docs(response_models={200: Simple})
    async def patch(self, path: UserPath) -> Simple:
        return Simple(id=path.user_id)


class StatusView(TypedView):
    async def get(self, path: UserPath) -> Simple | tuple[Aliased, Literal[HTTPStatus.NOT_FOUND]]:
        if path.user_id == 0:
            return Aliased(created_at=1), HTTPStatus.NOT_FOUND
        return Simple(id=path.user_id)

    async def post(self) -> tuple[Simple, Literal[201]]:
        return Simple(id=1), 201


class FilterView(TypedView):
    async def get(self, query: FilterQuery) -> FilterQuery:
        return query


class AnnotatedView(TypedView):
    async def get(self, query: UserQuery, path: UserPath, header: UserHeader, cookie: UserCookie) -> Simple:
        """Return something."""

    async def post(self, body: UserBody) -> Created[Simple]: ...

    async def put(self) -> Result[Simple, Aliased] | web.Response: ...

    async def patch(self) -> Simple | Aliased | tuple[Simple | Aliased, Literal[202, 203]] | None: ...

    async def delete(self) -> web.Response: ...

    async def options(self) -> tuple[Simple, HTTPStatus] | tuple[Simple, ...] | BaseModel: ...

    async def head(self): ...  # noqa: ANN201

    async def purge(self) -> Simple: ...


class DocumentedView(TypedView):
    @docs(tags=["Users"])
    async def get(self, path: UserPath) -> Simple: ...

    @docs(
        body_model=Simple,
        response_models={
            HTTPStatus.CREATED: Response(description="New user"),
            200: Aliased,
            404: Response(description="No user"),
        },
    )
    async def post(self, body: UserBody) -> Simple | Created[Simple]: ...


class InvalidRequestView(TypedView):
    async def get(self, path: UserPath) -> Simple: ...

    async def post(self, path: UserPath) -> Simple | tuple[Aliased, Literal[400]]: ...

    @docs(response_models={400: Response(description="Wrong ID")})
    async def put(self, path: UserPath) -> Simple: ...

    @docs(response_models={400: CustomError})
    async def patch(self, path: UserPath) -> Simple: ...

    @docs(path_model=UserPath)
    async def delete(self) -> Simple: ...


class CustomInvalidRequestView(InvalidRequestView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {422: Response(model=CustomError, description="Invalid")}


class NoInvalidRequestView(InvalidRequestView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {}


class ReferencedInvalidRequestView(InvalidRequestView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {400: Reference(ref="#/components/responses/Invalid")}

    @docs(response_models={200: Reference(ref="#/components/responses/Invalid")})
    async def put(self, path: UserPath) -> Simple: ...


class BrokenInvalidRequestView(InvalidRequestView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {400: {"desc": "Typo"}}


class ProtectedView(TypedView):
    async def check_access(self) -> None:
        if "Authorization" not in self.request.headers:
            assert self.request._read_bytes is None  # noqa: SLF001
            raise web.HTTPUnauthorized

    async def post(self, body: UserBody) -> UserBody:
        return body


class BrokenView(TypedView):
    async def get(self) -> dict:
        return {}

    async def post(self) -> Simple:
        return Simple.model_validate({})

    async def put(self) -> tuple:
        return HTTPStatus.CREATED, Simple(id=1)

    async def patch(self) -> tuple:
        return Simple(id=1), HTTPStatus.CREATED, {}

    async def delete(self) -> list:
        return [Simple(id=1), HTTPStatus.CREATED]
