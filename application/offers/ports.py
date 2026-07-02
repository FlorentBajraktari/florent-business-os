from typing import Optional, Protocol

from domain.offers.entities import Offer, OfferInput


class ClientExistenceChecker(Protocol):
    def exists(self, client_id: int) -> bool:
        ...


class OfferRepository(Protocol):
    def list_all(self) -> list[Offer]:
        ...

    def get_by_id(self, offer_id: int) -> Optional[Offer]:
        ...

    def create(self, offer_input: OfferInput) -> Offer:
        ...

    def update(self, offer_id: int, offer_input: OfferInput) -> Optional[Offer]:
        ...

    def delete(self, offer_id: int) -> bool:
        ...
