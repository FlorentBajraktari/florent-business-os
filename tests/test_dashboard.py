def test_dashboard_renders_migrated_slice(authenticated_client):
    response = authenticated_client.get("/")

    assert response.status_code == 200
    assert b"Dashboard" in response.data
    assert b"Clients" in response.data
    assert b"Recent Offers" in response.data
