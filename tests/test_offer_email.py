from models import Client, Offer, db


def test_offer_email_template_renders(authenticated_client, app):
    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None
        offer = Offer(
            client_id=client.id,
            service_name="Email Template Test",
            price=100,
            vat_rate=8.10,
            total=108.10,
            status="sent",
        )
        db.session.add(offer)
        db.session.commit()
        offer_id = offer.id

    response = authenticated_client.get(f"/offers/{offer_id}/email")

    assert response.status_code == 200
    assert b"Offer Email Template" in response.data
    assert b"Email Template Test" in response.data
    assert b"Subject: Your Offer from Florent Business OS" in response.data
