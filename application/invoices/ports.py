from typing import Optional, Protocol

from domain.invoices.entities import Invoice, OfferForInvoicing


class InvoiceRepository(Protocol):
    def list_all(self) -> list[Invoice]:
        ...

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        ...

    def get_offer_for_conversion(self, offer_id: int) -> Optional[OfferForInvoicing]:
        ...

    def create_from_offer(
        self,
        source_offer: OfferForInvoicing,
    ) -> Invoice:
        ...
