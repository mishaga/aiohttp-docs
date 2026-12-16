"""Helpers for references to components."""

import re
from collections.abc import Generator, Iterable, Mapping

from ._constants import LOCAL_REFERENCE_PATTERN, SCHEMA_REF_PREFIX
from ._enums import ComponentSection
from ._operation_helpers import find_operations
from ._schema_helpers import find_schema_names
from ._spec_models import Header, OpenApiSpecification, Operation, Parameter, Reference, SpecComponents


def validate_references(spec: OpenApiSpecification) -> None:
    """Raise ValueError if operations or components refer to components which are not defined."""
    sections = get_sections(spec.components or SpecComponents())
    references = [
        *(
            (source, *item)
            for source, operation in find_operations(spec)
            for item in find_operation_references(operation)
        ),
        *(
            (f"#/components/{section}/{name}", *item)
            for section, section_components in sections.items()
            for name, component in section_components.items()
            for item in _find_references(section, [component])
        ),
    ]

    errors: dict[str, None] = {}  # used as an ordered set
    error_sections: set[ComponentSection] = set()

    for source, section, ref in references:
        prefix = f"#/components/{section}/"
        is_defined = ref.startswith(prefix) and ref.removeprefix(prefix) in sections[section]
        if not is_defined and re.fullmatch(LOCAL_REFERENCE_PATTERN, ref):
            errors[f"{source}: {ref} (expected {prefix}<name>)"] = None
            error_sections.add(section)

    if errors:
        defined = [f"#/components/{section}/{name}" for section in sorted(error_sections) for name in sections[section]]
        msg = f"Undefined components: {'; '.join(errors)}. Defined in `components`: {', '.join(defined) or 'none'}"
        raise ValueError(msg)


def get_sections(components: SpecComponents) -> dict[ComponentSection, Mapping[str, object]]:
    """Return components which can be referred to."""
    return {
        ComponentSection.SCHEMAS: components.schemas or {},
        ComponentSection.RESPONSES: components.responses or {},
        ComponentSection.PARAMETERS: components.parameters or {},
        ComponentSection.EXAMPLES: components.examples or {},
        ComponentSection.REQUEST_BODIES: components.request_bodies or {},
        ComponentSection.HEADERS: components.headers or {},
        ComponentSection.LINKS: components.links or {},
        ComponentSection.CALLBACKS: components.callbacks or {},
    }


def resolve_parameter(parameter: Parameter | Reference, components: SpecComponents) -> Parameter | None:
    """Return the parameter which the reference points to, or None if it is not in the components."""
    if isinstance(parameter, Parameter):
        return parameter

    name = parameter.ref.removeprefix(f"#/components/{ComponentSection.PARAMETERS}/")
    return (components.parameters or {}).get(name)


def find_operation_references(operation: Operation) -> Generator[tuple[ComponentSection, str]]:
    """Find all references of the operation, and sections they must point to."""
    yield from _find_references(ComponentSection.PARAMETERS, operation.parameters or [])
    yield from _find_references(ComponentSection.REQUEST_BODIES, [operation.request_body])
    yield from _find_references(ComponentSection.RESPONSES, (operation.responses or {}).values())
    yield from _find_references(ComponentSection.CALLBACKS, (operation.callbacks or {}).values())


def _find_references(section: ComponentSection, items: Iterable[object]) -> Generator[tuple[ComponentSection, str]]:
    """Find references in the items, which belong to the section."""
    for item in items:
        if isinstance(item, Reference):
            yield section, item.ref
        elif isinstance(item, Parameter | Header):
            yield from _find_references(ComponentSection.SCHEMAS, [item.schema_])
            yield from _find_references(ComponentSection.EXAMPLES, (item.examples or {}).values())
        elif isinstance(item, dict) and section == ComponentSection.SCHEMAS:
            for name in find_schema_names(item):
                yield section, f"{SCHEMA_REF_PREFIX}{name}"
        # schemas of the content are generated
        elif isinstance(item, dict) and section == ComponentSection.RESPONSES:
            yield from _find_references(ComponentSection.HEADERS, item.get("headers", {}).values())
            yield from _find_references(ComponentSection.LINKS, item.get("links", {}).values())
