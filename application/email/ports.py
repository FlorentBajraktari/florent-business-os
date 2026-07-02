from typing import Optional, Protocol

from domain.email.entities import OfferEmailContext


class OfferEmailRepository(Protocol):
    def get_offer_context(self, offer_id: int) -> Optional[OfferEmailContext]:
        ...
