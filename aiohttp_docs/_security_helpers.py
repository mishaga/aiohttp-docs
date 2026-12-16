"""Helpers for security requirements."""

import re
from collections.abc import Collection, Iterable

from ._constants import COMPONENT_NAME_PATTERN, DOCS_ATTR_NAME
from ._inner_models import RouteInfo
from ._spec_models import SecurityRequirement


def validate_security_names(
    routes: Iterable[RouteInfo],
    *,
    security: list[SecurityRequirement] | None,
    defined_names: Collection[str],
) -> None:
    """Raise ValueError if security requirements refer to schemes which are not in `security_schemes`."""
    requirements = {"setup_docs()": security or []}
    for route in routes:
        docs_data = getattr(route.handler, DOCS_ATTR_NAME)
        requirements[f"{route.method} {route.path}"] = docs_data.get("security") or []

    errors = [
        f"{source}: {name}"
        for source, source_requirements in requirements.items()
        for requirement in source_requirements
        for name in requirement
        # OpenAPI 3.2 also allows a URI of a security scheme, it can't be checked here
        if name not in defined_names and re.fullmatch(COMPONENT_NAME_PATTERN, name)
    ]

    if errors:
        defined = ", ".join(defined_names) or "none"
        msg = f"Undefined security schemes: {'; '.join(errors)}. Defined in `security_schemes`: {defined}"
        raise ValueError(msg)
