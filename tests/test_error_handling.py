from pathlib import Path
from unittest.mock import patch

from app import create_app


def test_not_found_renders_simple_error_page(client):
    response = client.get("/missing-page")

    assert response.status_code == 404
    assert b"Page Not Found" in response.data
    assert b"The page you requested could not be found." in response.data


def test_method_not_allowed_renders_simple_error_page(authenticated_client):
    response = authenticated_client.get("/clients/1/delete")

    assert response.status_code == 405
    assert b"Method Not Allowed" in response.data


def test_unexpected_exception_is_logged_and_returns_simple_error_page(
    monkeypatch,
    tmp_path: Path,
):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("APP_LOG_LEVEL", "ERROR")
    database_path = tmp_path / "error_handling.db"

    app = create_app(
        {
            "TESTING": False,
            "PROPAGATE_EXCEPTIONS": False,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
            "SECRET_KEY": "test-secret-key",
        },
        seed_data=False,
    )

    @app.route("/boom")
    def boom():
        raise RuntimeError("boom")

    client = app.test_client()

    with patch.object(app.logger, "exception") as logger_exception:
        response = client.get("/boom")

    assert response.status_code == 500
    assert b"Something Went Wrong" in response.data
    assert b"An unexpected error occurred. Please try again later." in response.data
    logger_exception.assert_called_once()
    assert logger_exception.call_args.args[0] == "Unhandled exception during request"

    with app.app_context():
        from models import db

        db.session.remove()
        db.drop_all()
