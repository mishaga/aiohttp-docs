"""Models of birthdays."""

from datetime import date

from pydantic import RootModel


class Birthdays(RootModel[dict[str, date]]):
    """Birthdays by names."""
