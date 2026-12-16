"""Models with the same names as in `tests.models`."""

from pydantic import BaseModel


class Simple(BaseModel):
    title: str
