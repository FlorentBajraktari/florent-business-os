from sqlalchemy import func
from sqlalchemy.orm import joinedload

from domain.dashboard.entities import (
    DashboardStats,
    DashboardView,
    RecentDashboardInvoice,
    RecentDashboardOffer,
)
from models import Client, Invoice, Offer, db


class SqlAlchemyDashboardRepository:
    def get_dashboard_view(self) -> DashboardView:
        stats = DashboardStats(
            clients=Client.query.count(),
            offers=Offer.query.count(),
            invoices=Invoice.query.count(),
            revenue=db.session.query(func.coalesce(
                func.sum(Invoice.total), 0)).scalar(),
        )
        recent_offers = (
            Offer.query.options(joinedload(Offer.client))
            .order_by(Offer.created_at.desc())
            .limit(5)
            .all()
        )
        recent_invoices = (
            Invoice.query.options(joinedload(Invoice.client))
            .order_by(Invoice.issued_at.desc())
            .limit(5)
            .all()
        )
        return DashboardView(
            stats=stats,
            recent_offers=[
                RecentDashboardOffer(
                    id=offer.id,
                    client_name=offer.client.company_name,
                    service_name=offer.service_name,
                    status=offer.status,
                    total=offer.total,
                )
                for offer in recent_offers
            ],
            recent_invoices=[
                RecentDashboardInvoice(
                    id=invoice.id,
                    invoice_number=invoice.invoice_number,
                    client_name=invoice.client.company_name,
                    status=invoice.status,
                    total=invoice.total,
                )
                for invoice in recent_invoices
            ],
        )
