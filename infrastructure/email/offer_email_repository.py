from typing import Optional

from sqlalchemy.orm import joinedload

from domain.email.entities import OfferEmailClient, OfferEmailContext
from models import Offer as OfferModel


class SqlAlchemyOfferEmailRepository:
    def get_offer_context(self, offer_id: int) -> Optional[OfferEmailContext]:
        offer = OfferModel.query.options(joinedload(
            OfferModel.client)).filter_by(id=offer_id).first()
        if not offer:
            return None

        return OfferEmailContext(
            id=offer.id,
            service_name=offer.service_name,
            price=offer.price,
            vat_rate=offer.vat_rate,
            total=offer.total,
            client=OfferEmailClient(
                company_name=offer.client.company_name,
                contact_name=offer.client.contact_name,
            ),
        )
