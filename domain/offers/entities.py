from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


ALLOWED_OFFER_STATUSES = frozenset({"draft", "sent", "accepted", "invoiced"})


class OfferValidationError(ValueError):
    pass


@dataclass(frozen=True)
class OfferInput:
    client_id: int
    service_name: str
    price: Decimal
    vat_rate: Decimal
    status: str

    def normalized(self) -> "OfferInput":
        return OfferInput(
            client_id=self.client_id,
            service_name=self.service_name.strip(),
            price=self.price,
            vat_rate=self.vat_rate,
            status=self.status.strip().lower() or "draft",
        )

    def validate(self) -> None:
        if self.status not in ALLOWED_OFFER_STATUSES:
            raise OfferValidationError(
                f"Offer status must be one of: {', '.join(sorted(ALLOWED_OFFER_STATUSES))}."
            )
        if self.price < 0:
            raise OfferValidationError(
                "Offer price must be greater than or equal to 0.")
        if self.vat_rate < 0:
            raise OfferValidationError(
                "VAT rate must be greater than or equal to 0.")
        if self.client_id <= 0:
            raise OfferValidationError("A valid client must be selected.")

    def total(self) -> Decimal:
        multiplier = Decimal("1.00") + (self.vat_rate / Decimal("100"))
        return (self.price * multiplier).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )


@dataclass(frozen=True)
class Offer:
    id: int
    client_id: int
    client_name: str
    service_name: str
    price: Decimal
    vat_rate: Decimal
    total: Decimal
    status: str
    has_invoice: bool
