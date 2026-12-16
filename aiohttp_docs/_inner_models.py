from dataclasses import dataclass, field

from aiohttp.typedefs import Handler
from pydantic import BaseModel

from ._doc_models import ApiEndpoint


@dataclass(slots=True, kw_only=True)
class ResponseInfo:
    models: list[type[BaseModel]] = field(default_factory=list)
    description: str | None = None


@dataclass(slots=True, kw_only=True)
class RouteInfo:
    method: str
    path: str
    handler: Handler
    docs: ApiEndpoint
    responses: dict[int, ResponseInfo]  # `response_models` of the docs and responses found in annotations
