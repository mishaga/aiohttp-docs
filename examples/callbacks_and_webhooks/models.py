"""Pydantic models."""

from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ReportRequest(BaseModel):
    """Request for a report."""

    title: str
    callback_url: HttpUrl


class ReportStatus(BaseModel):
    """Status of a report."""

    id: int
    status: str


class Report(BaseModel):
    """Report."""

    id: int
    rows_count: int


class Maintenance(BaseModel):
    """Planned maintenance."""

    starts_at: datetime
    ends_at: datetime
