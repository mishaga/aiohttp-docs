"""Pydantic models."""

from typing import Literal

from pydantic import BaseModel, Field


class Card(BaseModel):
    """Payment with a card."""

    type: Literal["card"]
    number: str


class BankTransfer(BaseModel):
    """Payment with a bank transfer."""

    type: Literal["bank_transfer"]
    iban: str


class Payment(BaseModel):
    """Payment."""

    amount: int
    method: Card | BankTransfer = Field(discriminator="type")
