from typing import Optional

from application.invoices.ports import InvoiceRepository
from domain.invoices.entities import Invoice, InvoiceConversionResult


class ListInvoicesUseCase:
    def __init__(self, invoice_repository: InvoiceRepository) -> None:
        self._invoice_repository = invoice_repository

    def execute(self) -> list[Invoice]:
        return self._invoice_repository.list_all()


class GetInvoiceUseCase:
    def __init__(self, invoice_repository: InvoiceRepository) -> None:
        self._invoice_repository = invoice_repository

    def execute(self, invoice_id: int) -> Optional[Invoice]:
        return self._invoice_repository.get_by_id(invoice_id)


class ConvertOfferToInvoiceUseCase:
    def __init__(self, invoice_repository: InvoiceRepository) -> None:
        self._invoice_repository = invoice_repository

    def execute(self, offer_id: int) -> InvoiceConversionResult:
        source_offer = self._invoice_repository.get_offer_for_conversion(
            offer_id)
        if not source_offer:
            return InvoiceConversionResult(status="not_found")

        if source_offer.has_invoice:
            return InvoiceConversionResult(status="already_converted")

        invoice = self._invoice_repository.create_from_offer(
            source_offer=source_offer)
        return InvoiceConversionResult(status="created", invoice=invoice)
