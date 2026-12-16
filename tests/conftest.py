"""Configuration for tests."""

import pytest
from pytest_aiohttp.plugin import AiohttpClient

from tests.example_loader import ExampleLoader
from tests.spec_loader import SpecLoader


@pytest.fixture
def load_spec(aiohttp_client: AiohttpClient) -> SpecLoader:
    """Return a callable which builds an app with docs and returns its specification."""
    return SpecLoader(aiohttp_client)


@pytest.fixture
def load_example(aiohttp_client: AiohttpClient, monkeypatch: pytest.MonkeyPatch) -> ExampleLoader:
    """Return a callable which runs an example and returns a client for it."""
    return ExampleLoader(aiohttp_client, monkeypatch)
