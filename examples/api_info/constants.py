"""Constants."""

from typing import Final

from aiohttp_docs import Contact, Info, Licence, Server, ServerVariable

INFO: Final[Info] = Info(
    title="API info",
    version="1.2.3",
    summary="Short summary of the API",
    description="Long description, **Markdown** is supported",
    terms_of_service="https://example.com/terms",
    contact=Contact(name="Support", url="https://example.com/support", email="support@example.com"),
    licence=Licence(name="MIT", identifier="MIT"),
)

SERVERS: Final[list[Server]] = [
    Server(url="/", description="Current server"),
    Server(
        url="https://{region}.example.com:{port}",
        description="Regional servers",
        variables={
            "region": ServerVariable(default="eu", enum=["eu", "us"], description="Region"),
            "port": ServerVariable(default="443"),
        },
    ),
]
