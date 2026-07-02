from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class InvoiceClient:
    id: int
    company_name: str
    contact_name: str
    email: str
    address: Optional[str]


@dataclass(frozen=True)
class Invoice:
    id: int
    client: InvoiceClient
    offer_id: int
    invoice_number: str
    service_name: str
    price: Decimal
    vat_rate: Decimal
    total: Decimal
    status: str
    issued_at: datetime


@dataclass(frozen=True)
class OfferForInvoicing:
    offer_id: int
    client: InvoiceClient
    service_name: str
    price: Decimal
    vat_rate: Decimal
    total: Decimal
    has_invoice: bool


@dataclass(frozen=True)
class InvoiceConversionResult:
    status: str
    invoice: Optional[Invoice] = None
