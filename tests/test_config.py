from pathlib import Path

import pytest
from sqlalchemy import inspect

from app import create_app
from config import load_config
from models import User, db


def test_development_config_keeps_local_defaults(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("FLASK_ENV", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("SEED_SAMPLE_DATA", raising=False)
    monkeypatch.delenv("AUTO_RUN_MIGRATIONS", raising=False)
    monkeypatch.delenv("APP_DEBUG", raising=False)
    monkeypatch.delenv("APP_HOST", raising=False)
    monkeypatch.delenv("APP_PORT", raising=False)
    monkeypatch.delenv("APP_LOG_LEVEL", raising=False)

    config = load_config()

    assert config.environment == "development"
    assert config.secret_key == "dev-secret-key"
    assert config.database_uri == "sqlite:///business_os.db"
    assert config.seed_sample_data is True
    assert config.auto_run_migrations is True
    assert config.debug is True
    assert config.testing is False
    assert config.host == "127.0.0.1"
    assert config.port == 5000
    assert config.log_level == "DEBUG"
    assert config.session_cookie_secure is False
    assert config.session_cookie_samesite == "Lax"
    assert config.session_cookie_httponly is True
    assert config.session_lifetime_minutes == 60
    assert config.max_login_attempts == 5
    assert config.login_lockout_seconds == 900


def test_testing_config_is_explicit(monkeypatch):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("AUTO_RUN_MIGRATIONS", raising=False)
    monkeypatch.delenv("APP_LOG_LEVEL", raising=False)

    config = load_config()

    assert config.environment == "testing"
    assert config.secret_key == "test-secret-key"
    assert config.seed_sample_data is False
    assert config.auto_run_migrations is True
    assert config.debug is False
    assert config.testing is True
    assert config.log_level == "WARNING"
    assert config.session_cookie_secure is False


def test_production_config_requires_secret_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_LOG_LEVEL", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        load_config()


def test_production_config_disables_debug_by_default(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-secret")
    monkeypatch.setenv("APP_DEBUG", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_LOG_LEVEL", raising=False)

    config = load_config()

    assert config.environment == "production"
    assert config.auto_run_migrations is False
    assert config.debug is False
    assert config.testing is False
    assert config.log_level == "INFO"
    assert config.session_cookie_secure is True


def test_production_app_does_not_seed_default_admin(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "production-secret")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    database_path = tmp_path / "production_config.db"

    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
            "AUTO_RUN_MIGRATIONS": True,
        },
        seed_data=None,
    )

    with app.app_context():
        assert User.query.count() == 0
        db.session.remove()
        db.drop_all()


def test_create_app_exposes_runtime_settings(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("APP_HOST", "0.0.0.0")
    monkeypatch.setenv("APP_PORT", "5050")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("AUTO_RUN_MIGRATIONS", raising=False)
    monkeypatch.delenv("APP_LOG_LEVEL", raising=False)

    database_path = tmp_path / "runtime_settings.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
        },
        seed_data=False,
    )

    assert app.config["APP_HOST"] == "0.0.0.0"
    assert app.config["APP_PORT"] == 5050
    assert app.config["DEBUG"] is True
    assert app.config["AUTO_RUN_MIGRATIONS"] is True
    assert app.config["APP_LOG_LEVEL"] == "DEBUG"
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True

    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_existing_legacy_database_is_stamped_for_migrations(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    database_path = tmp_path / "legacy_schema.db"
    database_uri = f"sqlite:///{database_path.as_posix()}"

    bootstrap_app = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": database_uri,
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": False,
        },
        seed_data=False,
    )

    with bootstrap_app.app_context():
        db.create_all()
        db.session.remove()

    migrated_app = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": database_uri,
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": True,
        },
        seed_data=False,
    )

    with migrated_app.app_context():
        tables = set(inspect(db.engine).get_table_names())
        assert "alembic_version" in tables
        revision = db.session.execute(
            db.text("SELECT version_num FROM alembic_version LIMIT 1")
        ).scalar()
        assert revision == "5ba2e55553cf"
        db.session.remove()
        db.drop_all()


def test_legacy_database_with_empty_alembic_version_is_stamped(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    database_path = tmp_path / "legacy_empty_version.db"
    database_uri = f"sqlite:///{database_path.as_posix()}"

    bootstrap_app = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": database_uri,
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": False,
        },
        seed_data=False,
    )

    with bootstrap_app.app_context():
        db.create_all()
        db.session.execute(
            db.text("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"))
        db.session.commit()
        db.session.remove()

    migrated_app = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": database_uri,
            "SECRET_KEY": "test-secret-key",
            "AUTO_RUN_MIGRATIONS": True,
        },
        seed_data=False,
    )

    with migrated_app.app_context():
        revision = db.session.execute(
            db.text("SELECT version_num FROM alembic_version LIMIT 1")
        ).scalar()
        assert revision == "5ba2e55553cf"
        assert set(inspect(db.engine).get_table_names()).issuperset(
            {"alembic_version", "client", "invoice", "offer", "user"}
        )
        db.session.remove()
        db.drop_all()
