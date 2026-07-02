from pathlib import Path

from app import create_app
from models import User, db


def test_login_page_renders(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert b"Admin Login" in response.data
    assert b"csrf_token" in response.data


def test_valid_login_redirects_to_dashboard(client, csrf_token):
    response = client.post(
        "/login",
        data={
            "username": "admin",
            "password": "admin123",
            "csrf_token": csrf_token("/login"),
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_valid_login_sets_permanent_session(app, client, csrf_token):
    response = client.post(
        "/login",
        data={
            "username": "admin",
            "password": "admin123",
            "csrf_token": csrf_token("/login"),
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    with client.session_transaction() as session_state:
        assert session_state.permanent is True
        assert session_state["username"] == "admin"


def test_login_rejects_missing_csrf_token(client):
    response = client.post(
        "/login",
        data={"username": "admin", "password": "admin123"},
        follow_redirects=False,
    )

    assert response.status_code == 400


def test_login_is_throttled_after_repeated_failures(tmp_path: Path):
    database_path = tmp_path / "auth_throttle.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": True,
            "MAX_LOGIN_ATTEMPTS": 2,
            "LOGIN_LOCKOUT_SECONDS": 60,
        },
        seed_data=False,
    )

    with app.app_context():
        admin = User(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()

    client = app.test_client()

    def csrf_token() -> str:
        response = client.get("/login")
        return response.get_data(as_text=True).split('name="csrf_token" value="', 1)[1].split('"', 1)[0]

    first_response = client.post(
        "/login",
        data={
            "username": "admin",
            "password": "wrong-password",
            "csrf_token": csrf_token(),
        },
        follow_redirects=False,
    )
    second_response = client.post(
        "/login",
        data={
            "username": "admin",
            "password": "wrong-password",
            "csrf_token": csrf_token(),
        },
        follow_redirects=False,
    )
    blocked_response = client.post(
        "/login",
        data={
            "username": "admin",
            "password": "admin123",
            "csrf_token": csrf_token(),
        },
        follow_redirects=False,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert blocked_response.status_code == 429
    assert b"Too many login attempts" in blocked_response.data

    with app.app_context():
        db.session.remove()
        db.drop_all()
