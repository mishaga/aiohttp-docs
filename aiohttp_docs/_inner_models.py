from dataclasses import dataclass, field

from aiohttp.typedefs import Handler
from pydantic import BaseModel

from ._doc_models import ApiEndpoint
from ._spec_models import Header, Link, Reference


@dataclass(slots=True, kw_only=True)
class ResponseInfo:
    models: list[type[BaseModel]] = field(default_factory=list)
    description: str | None = None
    headers: dict[str, Header | Reference] = field(default_factory=dict)
    links: dict[str, Link | Reference] = field(default_factory=dict)
    reference: Reference | None = None  # if it is set, the other fields are not used


@dataclass(slots=True, kw_only=True)
class RouteInfo:
    method: str
    path: str
    handler: Handler | None  # callbacks and webhooks have no handlers
    docs: ApiEndpoint
    responses: dict[int, ResponseInfo]  # `response_models` of the docs and responses found in annotations
