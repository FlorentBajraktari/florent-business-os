from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class OfferEmailClient:
    company_name: str
    contact_name: str


@dataclass(frozen=True)
class OfferEmailContext:
    id: int
    service_name: str
    price: Decimal
    vat_rate: Decimal
    total: Decimal
    client: OfferEmailClient
