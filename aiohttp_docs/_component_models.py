"""Reusable components described by a user."""

from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints

from ._constants import COMPONENT_NAME_PATTERN
from ._doc_models import Callback, RequestBody, Response
from ._spec_base_model import SpecBaseModel
from ._spec_models import Example, Header, Link, Parameter

type ComponentName = Annotated[str, StringConstraints(pattern=f"^{COMPONENT_NAME_PATTERN}$")]


class Components(SpecBaseModel):
    """Components which endpoints refer to with `Reference`.

    Schemas of Pydantic models are added automatically, `schemas` is for the ones written by hand.
    Security schemes are passed to `setup_docs()` separately.
    """

    schemas: dict[ComponentName, dict[str, Any]] = Field(default_factory=dict)
    responses: dict[ComponentName, Response | type[BaseModel]] = Field(default_factory=dict)
    parameters: dict[ComponentName, Parameter] = Field(default_factory=dict)
    examples: dict[ComponentName, Example] = Field(default_factory=dict)
    request_bodies: dict[ComponentName, RequestBody | type[BaseModel]] = Field(default_factory=dict)
    headers: dict[ComponentName, Header] = Field(default_factory=dict)
    links: dict[ComponentName, Link] = Field(default_factory=dict)
    callbacks: dict[ComponentName, Callback] = Field(default_factory=dict)
