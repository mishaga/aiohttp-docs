# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`aiohttp-docs` is a Python library that auto-generates OpenAPI 3.2 / Swagger UI documentation for aiohttp web servers. Routes are annotated via a `@docs(...)` decorator; a single `setup_docs(app, ...)` call wires in the spec endpoint and Swagger UI.

**Python >=3.13** required. Uses `uv` as the package manager.

## Commands

```bash
# Setup
uv venv && make deps       # Create venv and install all dependencies, extras included
make pre-commit            # Install pre-commit hooks (ruff check --fix + ruff format)

# Development
make lint                  # ruff check --fix + ruff format
make test                  # uv run pytest
uv run mypy                # type check of aiohttp_docs, examples and tools
make test-ci               # pytest with coverage (no warnings)
make test-report           # pytest with HTML coverage report
make lock                  # uv lock --upgrade

# Run a single test
uv run pytest tests/test_file.py::test_name    # by name
uv run pytest -k 'pattern'                     # by keyword

# Run an example server (the list is in examples/README.md)
uv run -m examples.comprehensive

# Update bundled Swagger UI assets
uv run -m tools.update_swagger_ui
```

## Release

The version lives only in `pyproject.toml` (`uv version --bump patch` raises it). `.github/workflows/release.yml` runs on every push to main: it calls `ci.yml`, and if there is no GitHub release with the version yet, it builds the package, publishes it to PyPI (trusted publishing, the `pypi` environment), and creates the tag and the release, named by the bare version (`0.0.8`, no `v`). A push without a new version only runs CI

## Architecture

### Public API

`__init__.py` re-exports the intentional public surface. All implementation lives in `_`-prefixed private modules.

### Core Flow

1. **`@docs(...)` decorator** (`_decorator.py`) — attaches an `ApiEndpoint` TypedDict as `_openapi_docs` attribute on the original function; `@wraps` copies `__dict__` to the wrapper so the attribute is visible to the spec builder
2. **`build_openapi_spec(app, info)`** (`_spec_builder.py`) — iterates `app.router.routes()`, finds handlers with `_openapi_docs` and methods of `TypedView`, describes them as `RouteInfo` (`_route_helpers.py`), and builds the full OpenAPI 3.2 spec. Supports functions, bound methods, class-based views and `functools.partial` (`_wrapped_handler_helpers.py` looks for the docs, docstring and `__deprecated__` through it). Falls back to handler docstrings for descriptions and `__deprecated__` for deprecation. Methods without their own Path Item field (e.g. `CONNECT`, custom ones) go to `additionalOperations`. Operations are built in `_operation_builder.py`. `Callback` and `Webhook` (`_doc_models.py`) have an `ApiEndpoint` but no handler, `_callback_helpers.py` turns them into `RouteInfo` too, and their models go to `SchemaCollector` with the rest
3. **`add_missing_path_parameters(spec)`** (`_path_helpers.py`) — describes parameters of paths which are not documented as strings, OpenAPI requires all of them. It needs the ready specification to resolve references to parameters
4. **`validate_spec(spec)`** (`_spec_builder.py`) — checks the ready specification, `find_operations()` (`_operation_helpers.py`) walks through all its operations, including callbacks and webhooks. Raises `ValueError` if a security requirement refers to an undefined scheme, a `Reference` or `$ref` in a schema points to an undefined component (`_reference_helpers.py`), a `Link` points to an undefined operation or operation IDs are not unique (`_link_helpers.py`), `tags` are inconsistent (`_tag_helpers.py`), or a documented path parameter is not in the path (`_path_helpers.py`)
5. **`SchemaCollector`** (`_schema_collector.py`) — generates schemas for all documented models in a single `models_json_schema()` call, so Pydantic resolves name clashes and recursion. Bodies and parameters use `validation` mode, responses use `serialization` mode. Parameter models are described field by field and are not added to `components/schemas`, only the schemas they reference are. `SchemaGenerator` (`_schema_generator.py`) lets fields refer to components which Pydantic doesn't know, and omits `"default": null`
6. **`Components`** (`_component_models.py`) — reusable components described by a user, their models go to `SchemaCollector` too. `build_components()` (`_component_helpers.py`) renders them to `SpecComponents` (`_spec_models.py`) together with the generated schemas and security schemes. Response and request body objects of endpoints and components are rendered by the same functions (`_content_helpers.py`)
7. **Views** (`_views.py`) — `render_json_spec` and `render_swagger_html` render both responses once at startup; `json_spec_view` and `swagger_view` return them from the app storage (`APP_KEY_*` in `_constants.py`). Addresses of the specification and of the static files in the page are relative to it (`get_relative_url` in `_url_helpers.py`), so the page works behind a reverse proxy which adds a prefix to paths
8. **`setup_docs(app, ...)`** (`_setup.py`) — registers three named routes (names defined in `_constants.py`): static files (`docs.swagger.static`), JSON spec endpoint (`docs.openapi.spec`), and Swagger UI HTML page (`docs.swagger.ui`), and adds an `on_startup` hook which builds the spec. It must not be built earlier: routes may be added later, and a subapp gets its prefix only in `add_subapp()`

### TypedView

`TypedView` (`_typed_view.py`) is a `web.View` whose methods declare `path`, `query`, `header`, `cookie`, `body` arguments annotated with Pydantic models, and return a model (status 200), a `(model, status)` tuple or `web.Response`. Signatures are inspected in `__init_subclass__` (`_handler_helpers.py`), so mistakes raise `TypeError` on import. Data is read and validated in `_request_helpers.py`; invalid data gives `InvalidRequestError` (`_exceptions.py`), a subclass of `HTTPBadRequest` with JSON errors, which keeps the argument and the original error for middlewares. A body is read only if `Content-Type` of the request is JSON, otherwise the response is 415: a browser can send a body of another type from a page of another site (CSRF). The `check_access()` hook is called after the check of the method (405) and before the data is read. All its methods are documented by annotations (`get_typed_view_route_info` in `_route_helpers.py`), `@docs(...)` is optional and takes precedence; its `response_models` are merged with the annotated ones status by status. Models returned with a status which is not a `Literal` are not documented. Methods with arguments also get the responses from the `get_invalid_request_responses()` class method, which can be overridden; by default it is 400 with `ValidationErrorResponse` (`_error_models.py`), the model must match `render_errors()` in `_request_helpers.py`

`InjectableTypedView` (`di/_injectable_typed_view.py`) is `TypedView` combined with `InjectableView` of [aiohttp-di](https://pypi.org/project/aiohttp-di/), so its `__init__` receives dependencies. aiohttp-di is an optional dependency (the `di` extra), so the class lives in the `aiohttp_docs.di` subpackage and is not imported by `aiohttp_docs/__init__.py`; without aiohttp-di the import of `aiohttp_docs.di` raises `ModuleNotFoundError` with a hint how to install it. CI installs all extras

### Key Design Decisions

- **Pydantic models for OpenAPI structures** (`_spec_models.py`) — snake_case fields, `serialization_alias` gives the names from the specification (e.g. `location` → `in`), unknown fields are forbidden by `SpecBaseModel`. `@docs(...)` arguments (`_doc_models.py`) are TypedDicts, their unknown fields are rejected in `_doc_validators.py`, as well as one value where a list or a dict is expected (`tags="Users"`). The decorator itself rejects classes
- **Pydantic for user schemas** — `models_json_schema()` generates requestBody/response schemas; `model_fields` with alias awareness generates parameters
- **Template substitution** — Swagger UI `index.html` uses `string.Template` with `$path`, `$static`, `$layout` placeholders. The script in it is generated by `tools/update_swagger_ui/_update_index_file.py`, so change both
- **Bundled Swagger UI** — static assets live in `aiohttp_docs/swagger/`, together with `LICENSE` and `NOTICE` of Swagger UI: it is distributed under the Apache License 2.0, which requires them to go with the files; `tools/update_swagger_ui/` takes new versions from the npm registry (the `swagger-ui-dist` package): it compares SHA-512 of the archive with the published one, prepares the files in a temporary directory, and replaces the old ones only when the new ones are ready

### Testing

Tests use `pytest-aiohttp` for async handler testing.

## Code Style

- **Ruff** is the sole linter/formatter: line length 120, double quotes, spaces, Google docstring convention
- All ruff rules enabled except Q000, Q003, COM812, CPY001 (and D, PLR2004, S101 in tests)
- Pre-commit hooks enforce formatting on commit