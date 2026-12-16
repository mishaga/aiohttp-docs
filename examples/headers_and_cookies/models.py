"""Pydantic models."""

from typing import Literal

from pydantic import BaseModel, Field


class SettingsHeaders(BaseModel):
    """Headers."""

    request_id: str = Field(alias="x-request-id", description="ID for tracing")
    client_version: str | None = Field(default=None, alias="x-client-version", examples=["1.0.0"])


class SettingsCookies(BaseModel):
    """Cookies."""

    theme: Literal["light", "dark"] = "light"


class Settings(BaseModel):
    """Settings."""

    request_id: str
    client_version: str | None
    theme: str
