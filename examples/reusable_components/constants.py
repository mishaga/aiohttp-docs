"""Constants."""

from typing import Final

from aiohttp_docs import (
    Components,
    Example,
    Header,
    Parameter,
    ParameterType,
    Reference,
    RequestBody,
    Response,
)

from .models import BookBody, ErrorResponse

NOT_FOUND: Final[Reference] = Reference(ref="#/components/responses/NotFound")
BOOK_BODY: Final[Reference] = Reference(ref="#/components/requestBodies/Book")
LANGUAGE: Final[Reference] = Reference(ref="#/components/parameters/Language")
TOTAL_COUNT: Final[Reference] = Reference(ref="#/components/headers/TotalCount")
ENGLISH: Final[Reference] = Reference(ref="#/components/examples/English")

COMPONENTS: Final[Components] = Components(
    responses={"NotFound": Response(model=ErrorResponse, description="Book not found")},
    request_bodies={"Book": RequestBody(model=BookBody, description="Data of a book")},
    parameters={
        "Language": Parameter(
            name="Accept-Language",
            location=ParameterType.HEADER,
            required=False,
            description="Language of the response",
            schema_={"type": "string", "default": "en"},
            examples={"English": ENGLISH},
        ),
    },
    headers={"TotalCount": Header(description="Number of all books", schema_={"type": "integer"})},
    examples={"English": Example(value="en", summary="English")},
)
