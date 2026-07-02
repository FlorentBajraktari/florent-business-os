from models import Client, Invoice, Offer, db


def test_invoice_conversion_and_read_flow(app, authenticated_client, csrf_token):
    marker = "Invoice Automated Test"

    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None
        client_id = client.id

    create_payload = {
        "client_id": str(client_id),
        "service_name": marker,
        "price": "150.00",
        "vat_rate": "8.10",
        "status": "sent",
    }
    response = authenticated_client.post(
        "/offers/new",
        data={**create_payload, "csrf_token": csrf_token("/offers/new")},
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        offer = Offer.query.filter_by(service_name=marker).first()
        assert offer is not None
        offer_id = offer.id

    response = authenticated_client.post(
        f"/offers/{offer_id}/convert",
        data={"csrf_token": csrf_token("/offers")},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/invoices")

    with app.app_context():
        converted_offer = db.session.get(Offer, offer_id)
        assert converted_offer is not None
        assert converted_offer.status == "invoiced"
        invoice = Invoice.query.filter_by(offer_id=offer_id).first()
        assert invoice is not None
        invoice_id = invoice.id
        invoice_number = invoice.invoice_number
        assert invoice_number.startswith("INV-")

    response = authenticated_client.get("/invoices")
    assert response.status_code == 200
    assert marker.encode() in response.data

    response = authenticated_client.get(f"/invoices/{invoice_id}")
    assert response.status_code == 200
    assert marker.encode() in response.data
    assert invoice_number.encode() in response.data


def test_invoice_conversion_rejects_missing_csrf(app, authenticated_client, csrf_token):
    marker = "Invoice Missing CSRF"

    with app.app_context():
        client = Client.query.order_by(Client.id.asc()).first()
        assert client is not None
        client_id = client.id

    response = authenticated_client.post(
        "/offers/new",
        data={
            "client_id": str(client_id),
            "service_name": marker,
            "price": "150.00",
            "vat_rate": "8.10",
            "status": "sent",
            "csrf_token": csrf_token("/offers/new"),
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        offer = Offer.query.filter_by(service_name=marker).first()
        assert offer is not None
        offer_id = offer.id

    response = authenticated_client.post(
        f"/offers/{offer_id}/convert",
        follow_redirects=False,
    )

    assert response.status_code == 400
