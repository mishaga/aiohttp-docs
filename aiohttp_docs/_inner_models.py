from dataclasses import dataclass

from aiohttp.typedefs import Handler


@dataclass(slots=True, kw_only=True)
class RouteInfo:
    method: str
    path: str
    handler: Handler
