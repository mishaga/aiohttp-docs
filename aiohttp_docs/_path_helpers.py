"""Helpers for parameters of paths."""

import re

from ._constants import PATH_PARAMETER_PATTERN
from ._enums import ParameterType
from ._operation_helpers import get_path_item_operations
from ._reference_helpers import resolve_parameter
from ._spec_models import OpenApiSpecification, Operation, Parameter, SpecComponents


def get_path_names(path: str) -> list[str]:
    """Return names of parameters in the path."""
    return re.findall(PATH_PARAMETER_PATTERN, path)


def validate_path_parameters(spec: OpenApiSpecification) -> None:
    """Raise ValueError if documented path parameters are not in the path."""
    components = spec.components or SpecComponents()
    errors = []

    for path, path_item in spec.paths.items():
        names = get_path_names(path)
        for method, operation in get_path_item_operations(path_item):
            for parameter in operation.parameters or []:
                resolved = resolve_parameter(parameter, components)
                if resolved and resolved.location == ParameterType.PATH and resolved.name not in names:
                    errors.append(f"{method} {path}: {resolved.name}")

    if errors:
        msg = f"Documented path parameters are not in the path: {'; '.join(errors)}"
        raise ValueError(msg)


def add_missing_path_parameters(spec: OpenApiSpecification) -> None:
    """Describe parameters of paths which are not documented, as OpenAPI requires all of them to be described.

    Nothing is known about their types, so they are strings. Callbacks and webhooks have no such parameters.
    """
    components = spec.components or SpecComponents()

    for path, path_item in spec.paths.items():
        names = get_path_names(path)
        for _, operation in get_path_item_operations(path_item):
            missing = get_missing_path_parameters(names, operation, components)
            if missing:
                operation.parameters = [*missing, *(operation.parameters or [])]


def get_missing_path_parameters(names: list[str], operation: Operation, components: SpecComponents) -> list[Parameter]:
    """Return parameters with the given names which are not described in the operation."""
    parameters = [resolve_parameter(parameter, components) for parameter in operation.parameters or []]
    if None in parameters:
        return []  # any parameter may be described in another document, and they must not be duplicated

    described = {parameter.name for parameter in parameters if parameter and parameter.location == ParameterType.PATH}
    return [
        Parameter(name=name, location=ParameterType.PATH, required=True, schema_={"type": "string"})
        for name in names
        if name not in described
    ]
