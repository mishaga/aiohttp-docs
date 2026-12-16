"""Models of payments."""

from typing import Literal

from pydantic import BaseModel, Field, PositiveInt, computed_field


class Card(BaseModel):
    """Payment with a card."""

    type: Literal["card"]
    number: str


class BankTransfer(BaseModel):
    """Payment with a bank transfer."""

    type: Literal["bank_transfer"]
    iban: str


class Payment(BaseModel):
    """Payment, its schemas in a request and in a response are different."""

    amount: PositiveInt
    fee: int = Field(default=0, ge=0)
    method: Card | BankTransfer = Field(discriminator="type", serialization_alias="paymentMethod")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total(self) -> int:
        """Amount with the fee, it is only in a response."""
        return self.amount + self.fee
