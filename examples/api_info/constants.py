"""Constants."""

from typing import Final

from aiohttp_docs import Contact, ExternalDocumentation, Info, Licence, Server, ServerVariable, Tag

INFO: Final[Info] = Info(
    title="API info",
    version="1.2.3",
    summary="Short summary of the API",
    description="Long description, **Markdown** is supported",
    terms_of_service="https://example.com/terms",
    contact=Contact(name="Support", url="https://example.com/support", email="support@example.com"),
    licence=Licence(name="MIT", identifier="MIT"),
)

EXTERNAL_DOCS: Final[ExternalDocumentation] = ExternalDocumentation(
    url="https://example.com/guide",
    description="User guide",
)

# Tags are shown in this order
TAGS: Final[list[Tag]] = [
    Tag(name="System", summary="System endpoints", description="Endpoints for **monitoring**"),
    Tag(
        name="Version",
        description="Version of the API",
        external_docs=ExternalDocumentation(url="https://example.com/changelog", description="Changelog"),
        parent="System",
    ),
]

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
