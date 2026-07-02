from decimal import Decimal
from unittest.mock import patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from domain.crm.entities import ClientInput
from domain.offers.entities import OfferInput
from infrastructure.crm.client_repository import SqlAlchemyClientRepository
from infrastructure.invoices.invoice_repository import SqlAlchemyInvoiceRepository
from infrastructure.invoices.number_generator import SequentialInvoiceNumberGenerator
from infrastructure.offers.offer_repository import SqlAlchemyOfferRepository
from models import Client, Invoice, Offer, db


def test_client_repository_rolls_back_failed_commit(app):
    repository = SqlAlchemyClientRepository()

    with app.app_context():
        with patch.object(db.session, "rollback", wraps=db.session.rollback) as rollback_mock:
            with patch.object(db.session, "commit", side_effect=SQLAlchemyError("boom")):
                with pytest.raises(SQLAlchemyError):
                    repository.create(
                        ClientInput(
                            company_name="Rollback Client",
                            contact_name="Rollback Contact",
                            email="rollback@example.com",
                            phone=None,
                            address=None,
                            notes=None,
                        )
                    )

            rollback_mock.assert_called_once()


def test_offer_repository_rolls_back_failed_commit(app):
    repository = SqlAlchemyOfferRepository()

    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None

        with patch.object(db.session, "rollback", wraps=db.session.rollback) as rollback_mock:
            with patch.object(db.session, "commit", side_effect=SQLAlchemyError("boom")):
                with pytest.raises(SQLAlchemyError):
                    repository.create(
                        OfferInput(
                            client_id=client.id,
                            service_name="Rollback Offer",
                            price=Decimal("100.00"),
                            vat_rate=Decimal("8.10"),
                            status="draft",
                        )
                    )

            rollback_mock.assert_called_once()


def test_invoice_repository_rolls_back_failed_commit(app):
    repository = SqlAlchemyInvoiceRepository(
        SequentialInvoiceNumberGenerator())

    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None
        offer = Offer(
            client_id=client.id,
            service_name="Rollback Invoice Offer",
            price=150,
            vat_rate=8.10,
            total=162.15,
            status="sent",
        )
        db.session.add(offer)
        db.session.commit()
        source_offer = repository.get_offer_for_conversion(offer.id)
        assert source_offer is not None

        with patch.object(db.session, "commit", side_effect=SQLAlchemyError("boom")):
            with pytest.raises(SQLAlchemyError):
                repository.create_from_offer(source_offer)

        db.session.expire_all()
        refreshed_offer = db.session.get(Offer, offer.id)
        assert refreshed_offer is not None
        assert refreshed_offer.status == "sent"
        assert Invoice.query.filter_by(offer_id=offer.id).count() == 0
