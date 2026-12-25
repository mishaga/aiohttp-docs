"""Models for tests of `TypedView`."""

from __future__ import annotations

from datetime import datetime  # noqa: TC003
from http import HTTPStatus
from typing import Annotated, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, Json, RootModel

from tests.enums import Color, Permission  # noqa: TC001

type Ids = list[int]
type Created[T] = tuple[T, Literal[HTTPStatus.CREATED]]
type Result[T, E] = Annotated[tuple[E, Literal[HTTPStatus.CONFLICT]], "error"] | T


class UserPath(BaseModel):
    user_id: int


class UserQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    created_after: datetime | None = None
    ids: Ids = []
    colors: Annotated[set[Color], Field(alias="color")] = set()
    tags: Annotated[list[Tag], Field(max_length=5)] | None = Field(
        default=None, validation_alias=AliasChoices("tag", "label")
    )


class Numbers(RootModel[list[int]]):
    pass


class FilterQuery(BaseModel):
    json_ids: Json[list[int]] = []
    optional_json_ids: Json[list[int]] | None = None
    numbers: Numbers | None = None
    permission: Permission | None = None


class UserHeader(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_by_name=True)

    request_id: int = Field(alias="X-Request-Id")
    versions: tuple[int, ...] = Field(default=(), alias="x-version")
    accept: str | None = None


class UserCookie(BaseModel):
    theme: Color = "red"


class UserBody(BaseModel):
    name: str = Field(min_length=2)


class UserBodies(RootModel[list[UserBody]]):
    pass


class Echo(BaseModel):
    """Arguments passed to a handler."""

    path: UserPath | None = None
    query: UserQuery | None = None
    header: UserHeader | None = None
    cookie: UserCookie | None = None
    body: UserBody | None = None


class Aliased(BaseModel):
    created_at: int = Field(serialization_alias="createdAt")


class CustomError(BaseModel):
    message: str


class Tag(RootModel[str]):
    """It is defined after the model which uses it."""
