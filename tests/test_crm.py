from models import Client, db


def test_crm_crud_flow(app, authenticated_client, csrf_token):
    marker = "CRM Automated Test Client"

    response = authenticated_client.get("/clients")
    assert response.status_code == 200
    assert b"CRM" in response.data

    create_payload = {
        "company_name": marker,
        "contact_name": "CRM User",
        "email": "crm@example.com",
        "phone": "+41 79 000 00 00",
        "address": "CRM Street 1",
        "notes": "created by pytest",
    }
    response = authenticated_client.post(
        "/clients/new",
        data={**create_payload, "csrf_token": csrf_token("/clients/new")},
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        created = Client.query.filter_by(company_name=marker).first()
        assert created is not None
        client_id = created.id

    response = authenticated_client.get(f"/clients/{client_id}/edit")
    assert response.status_code == 200
    assert marker.encode() in response.data

    update_payload = {
        "company_name": marker,
        "contact_name": "Updated CRM User",
        "email": "updated-crm@example.com",
        "phone": "+41 79 111 11 11",
        "address": "CRM Street 2",
        "notes": "updated by pytest",
    }
    response = authenticated_client.post(
        f"/clients/{client_id}/edit",
        data={
            **update_payload,
            "csrf_token": csrf_token(f"/clients/{client_id}/edit"),
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        updated = db.session.get(Client, client_id)
        assert updated is not None
        assert updated.contact_name == "Updated CRM User"
        assert updated.email == "updated-crm@example.com"

    response = authenticated_client.post(
        f"/clients/{client_id}/delete",
        data={"csrf_token": csrf_token("/clients")},
        follow_redirects=False,
    )
    assert response.status_code == 302

    with app.app_context():
        deleted = db.session.get(Client, client_id)
        assert deleted is None


def test_client_create_rejects_missing_csrf(authenticated_client):
    response = authenticated_client.post(
        "/clients/new",
        data={
            "company_name": "Missing CSRF Client",
            "contact_name": "CRM User",
            "email": "crm@example.com",
            "phone": "+41 79 000 00 00",
            "address": "CRM Street 1",
            "notes": "created by pytest",
        },
        follow_redirects=False,
    )

    assert response.status_code == 400
