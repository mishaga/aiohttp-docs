"""Configuration for tests."""

import pytest
from pytest_aiohttp.plugin import AiohttpClient

from tests.spec_loader import SpecLoader


@pytest.fixture
def load_spec(aiohttp_client: AiohttpClient) -> SpecLoader:
    """Return a callable which builds an app with docs and returns its specification."""
    return SpecLoader(aiohttp_client)
