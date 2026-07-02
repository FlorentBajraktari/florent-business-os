from typing import Optional
from uuid import uuid4

from domain.invoices.entities import Invoice, InvoiceClient, OfferForInvoicing
from infrastructure.persistence.transaction import rollback_on_failure
from models import Invoice as InvoiceModel
from models import Offer as OfferModel
from models import db


class SqlAlchemyInvoiceRepository:
    def __init__(self, invoice_number_generator) -> None:
        self._invoice_number_generator = invoice_number_generator

    def list_all(self) -> list[Invoice]:
        invoices = InvoiceModel.query.order_by(
            InvoiceModel.issued_at.desc()).all()
        return [self._to_entity(invoice) for invoice in invoices]

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        invoice = db.session.get(InvoiceModel, invoice_id)
        if not invoice:
            return None
        return self._to_entity(invoice)

    def get_offer_for_conversion(self, offer_id: int) -> Optional[OfferForInvoicing]:
        offer = db.session.get(OfferModel, offer_id)
        if not offer:
            return None

        return OfferForInvoicing(
            offer_id=offer.id,
            client=self._to_client_entity(offer.client),
            service_name=offer.service_name,
            price=offer.price,
            vat_rate=offer.vat_rate,
            total=offer.total,
            has_invoice=offer.invoice is not None,
        )

    def create_from_offer(
        self,
        source_offer: OfferForInvoicing,
    ) -> Invoice:
        def operation() -> Invoice:
            offer = db.session.get(OfferModel, source_offer.offer_id)
            invoice = InvoiceModel(
                client_id=source_offer.client.id,
                offer_id=source_offer.offer_id,
                invoice_number=f"PENDING-{uuid4().hex}",
                service_name=source_offer.service_name,
                price=source_offer.price,
                vat_rate=source_offer.vat_rate,
                total=source_offer.total,
                status="issued",
            )
            offer.status = "invoiced"
            db.session.add(invoice)
            db.session.flush()
            invoice.invoice_number = self._invoice_number_generator.format(
                invoice.id)
            db.session.commit()
            return self._to_entity(invoice)

        return rollback_on_failure(operation)

    def _to_entity(self, invoice: InvoiceModel) -> Invoice:
        return Invoice(
            id=invoice.id,
            client=self._to_client_entity(invoice.client),
            offer_id=invoice.offer_id,
            invoice_number=invoice.invoice_number,
            service_name=invoice.service_name,
            price=invoice.price,
            vat_rate=invoice.vat_rate,
            total=invoice.total,
            status=invoice.status,
            issued_at=invoice.issued_at,
        )

    @staticmethod
    def _to_client_entity(client) -> InvoiceClient:
        return InvoiceClient(
            id=client.id,
            company_name=client.company_name,
            contact_name=client.contact_name,
            email=client.email,
            address=client.address,
        )
