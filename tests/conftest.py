from models import Client, User, db
from app import create_app
from pathlib import Path
import re
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


CSRF_TOKEN_PATTERN = re.compile(
    r'name="csrf_token" value="([^"]+)"'
)


@pytest.fixture()
def app(tmp_path: Path):
    database_path = tmp_path / "test_business_os.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": True,
        },
        seed_data=False,
    )

    with app.app_context():
        admin = User(username="admin")
        admin.set_password("admin123")
        client = Client(
            company_name="Fixture Client SA",
            contact_name="Fixture Contact",
            email="fixture@example.com",
            phone="+41 21 000 00 00",
            address="Rue de Fixture 1",
            notes="fixture data",
        )
        db.session.add_all([admin, client])
        db.session.commit()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def csrf_token(client):
    def _csrf_token(path: str) -> str:
        response = client.get(path)
        assert response.status_code == 200
        match = CSRF_TOKEN_PATTERN.search(response.get_data(as_text=True))
        assert match is not None, f"No CSRF token found on {path}"
        return match.group(1)

    return _csrf_token


@pytest.fixture()
def authenticated_client(client, csrf_token):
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
    return client
