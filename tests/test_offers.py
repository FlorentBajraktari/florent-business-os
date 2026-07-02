import pytest

from models import Client, Offer, db


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (
            {
                "client_id": "1",
                "service_name": "Invalid Status Offer",
                "price": "100.00",
                "vat_rate": "8.10",
                "status": "broken",
            },
            b"Offer status must be one of",
        ),
        (
            {
                "client_id": "1",
                "service_name": "Negative Price Offer",
                "price": "-10.00",
                "vat_rate": "8.10",
                "status": "draft",
            },
            b"Offer price must be greater than or equal to 0.",
        ),
        (
            {
                "client_id": "1",
                "service_name": "Negative VAT Offer",
                "price": "10.00",
                "vat_rate": "-1.00",
                "status": "draft",
            },
            b"VAT rate must be greater than or equal to 0.",
        ),
        (
            {
                "client_id": "999999",
                "service_name": "Missing Client Offer",
                "price": "10.00",
                "vat_rate": "8.10",
                "status": "draft",
            },
            b"Selected client does not exist.",
        ),
    ],
)
def test_offer_validation_rules_return_400(authenticated_client, payload, message):
    response = authenticated_client.get("/offers/new")
    assert response.status_code == 200
    csrf_token = response.get_data(as_text=True).split(
        'name="csrf_token" value="', 1)[1].split('"', 1)[0]

    response = authenticated_client.post(
        "/offers/new",
        data={**payload, "csrf_token": csrf_token},
    )

    assert response.status_code == 400
    assert message in response.data


def test_offer_crud_flow(app, authenticated_client, csrf_token):
    marker = "Offer Automated Test"

    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None
        client_id = client.id

    response = authenticated_client.get("/offers")
    assert response.status_code == 200
    assert b"Offers" in response.data

    create_payload = {
        "client_id": str(client_id),
        "service_name": marker,
        "price": "100.00",
        "vat_rate": "8.10",
        "status": "draft",
    }
    response = authenticated_client.post(
        "/offers/new",
        data={**create_payload, "csrf_token": csrf_token("/offers/new")},
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        created = Offer.query.filter_by(service_name=marker).first()
        assert created is not None
        offer_id = created.id
        assert str(created.total) == "108.10"

    update_payload = {
        "client_id": str(client_id),
        "service_name": marker,
        "price": "200.00",
        "vat_rate": "8.10",
        "status": "sent",
    }
    response = authenticated_client.post(
        f"/offers/{offer_id}/edit",
        data={
            **update_payload,
            "csrf_token": csrf_token(f"/offers/{offer_id}/edit"),
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        updated = db.session.get(Offer, offer_id)
        assert updated is not None
        assert str(updated.total) == "216.20"
        assert updated.status == "sent"

    response = authenticated_client.post(
        f"/offers/{offer_id}/delete",
        data={"csrf_token": csrf_token("/offers")},
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        deleted = db.session.get(Offer, offer_id)
        assert deleted is None


def test_offer_create_rejects_missing_csrf(authenticated_client):
    response = authenticated_client.post(
        "/offers/new",
        data={
            "client_id": "1",
            "service_name": "Missing CSRF Offer",
            "price": "100.00",
            "vat_rate": "8.10",
            "status": "draft",
        },
        follow_redirects=False,
    )

    assert response.status_code == 400
