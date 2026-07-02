from typing import Optional

from domain.offers.entities import Offer, OfferInput
from infrastructure.persistence.transaction import commit_with_rollback
from models import Offer as OfferModel
from models import db


class SqlAlchemyOfferRepository:
    def list_all(self) -> list[Offer]:
        offers = OfferModel.query.order_by(OfferModel.created_at.desc()).all()
        return [self._to_entity(offer) for offer in offers]

    def get_by_id(self, offer_id: int) -> Optional[Offer]:
        offer = db.session.get(OfferModel, offer_id)
        if not offer:
            return None
        return self._to_entity(offer)

    def create(self, offer_input: OfferInput) -> Offer:
        offer = OfferModel(
            client_id=offer_input.client_id,
            service_name=offer_input.service_name,
            price=offer_input.price,
            vat_rate=offer_input.vat_rate,
            total=offer_input.total(),
            status=offer_input.status,
        )
        db.session.add(offer)
        return commit_with_rollback(lambda: self._to_entity(offer))

    def update(self, offer_id: int, offer_input: OfferInput) -> Optional[Offer]:
        offer = db.session.get(OfferModel, offer_id)
        if not offer:
            return None

        offer.client_id = offer_input.client_id
        offer.service_name = offer_input.service_name
        offer.price = offer_input.price
        offer.vat_rate = offer_input.vat_rate
        offer.total = offer_input.total()
        offer.status = offer_input.status
        return commit_with_rollback(lambda: self._to_entity(offer))

    def delete(self, offer_id: int) -> bool:
        offer = db.session.get(OfferModel, offer_id)
        if not offer:
            return False

        db.session.delete(offer)
        return commit_with_rollback(lambda: True)

    @staticmethod
    def _to_entity(offer: OfferModel) -> Offer:
        return Offer(
            id=offer.id,
            client_id=offer.client_id,
            client_name=offer.client.company_name,
            service_name=offer.service_name,
            price=offer.price,
            vat_rate=offer.vat_rate,
            total=offer.total,
            status=offer.status,
            has_invoice=offer.invoice is not None,
        )
