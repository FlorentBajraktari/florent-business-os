from typing import Optional

from application.email.ports import OfferEmailRepository
from domain.email.entities import OfferEmailContext


class GetOfferEmailContextUseCase:
    def __init__(self, offer_email_repository: OfferEmailRepository) -> None:
        self._offer_email_repository = offer_email_repository

    def execute(self, offer_id: int) -> Optional[OfferEmailContext]:
        return self._offer_email_repository.get_offer_context(offer_id)
