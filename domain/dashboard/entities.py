from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DashboardStats:
    clients: int
    offers: int
    invoices: int
    revenue: Decimal


@dataclass(frozen=True)
class RecentDashboardOffer:
    id: int
    client_name: str
    service_name: str
    status: str
    total: Decimal


@dataclass(frozen=True)
class RecentDashboardInvoice:
    id: int
    invoice_number: str
    client_name: str
    status: str
    total: Decimal


@dataclass(frozen=True)
class DashboardView:
    stats: DashboardStats
    recent_offers: list[RecentDashboardOffer]
    recent_invoices: list[RecentDashboardInvoice]
