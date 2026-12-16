from datetime import date
from typing import Annotated, Literal

from pydantic import AliasChoices, BaseModel, Field, computed_field
from pydantic.json_schema import SkipJsonSchema

from aiohttp_docs import Example, Reference
from tests.enums import Color


class Simple(BaseModel):
    id: int


class Node(BaseModel):
    value: int
    children: list["Node"] = []


class Page[T](BaseModel):
    items: list[T]


class Cat(BaseModel):
    kind: Literal["cat"]


class Dog(BaseModel):
    kind: Literal["dog"]


class Owner(BaseModel):
    pet: Annotated[Cat | Dog, Field(discriminator="kind")]


class WithComputedField(BaseModel):
    first: str
    nickname: str | None = None

    @computed_field
    @property
    def full(self) -> str:
        return self.first


class PathParams(BaseModel):
    id: int = 1


class QueryParams(BaseModel):
    date_from: date = Field(alias="from", description="Start", examples=[Example(value=date(2020, 1, 1))])
    validation: int = Field(validation_alias="validation-alias")
    choices: int = Field(validation_alias=AliasChoices("first", "second"))
    serialization: int = Field(serialization_alias="never-used-in-requests")
    color: Color | None = None
    limit: int = Field(default=10, examples=[0, 20, 20])
    hidden: SkipJsonSchema[int] = 0


class ReferencedExampleParams(BaseModel):
    color: str = Field(examples=[Reference(ref="#/components/examples/Red"), "green"])


class ReferencedSchema(BaseModel):
    color: str = Field(json_schema_extra={"$ref": "#/components/schemas/Color"})
