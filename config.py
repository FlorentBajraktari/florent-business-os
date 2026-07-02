import os
from dataclasses import dataclass
from typing import Any


def _read_bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _read_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


@dataclass(frozen=True)
class AppConfig:
    environment: str
    secret_key: str
    database_uri: str
    seed_sample_data: bool
    auto_run_migrations: bool
    debug: bool
    testing: bool
    host: str
    port: int
    log_level: str
    session_cookie_secure: bool
    session_cookie_samesite: str
    session_cookie_httponly: bool
    session_lifetime_minutes: int
    max_login_attempts: int
    login_lockout_seconds: int
    csrf_enabled: bool = True
    sqlalchemy_track_modifications: bool = False

    def to_flask_config(self) -> dict[str, Any]:
        return {
            "ENVIRONMENT": self.environment,
            "SECRET_KEY": self.secret_key,
            "SQLALCHEMY_DATABASE_URI": self.database_uri,
            "SQLALCHEMY_TRACK_MODIFICATIONS": self.sqlalchemy_track_modifications,
            "SEED_SAMPLE_DATA": self.seed_sample_data,
            "AUTO_RUN_MIGRATIONS": self.auto_run_migrations,
            "DEBUG": self.debug,
            "TESTING": self.testing,
            "APP_HOST": self.host,
            "APP_PORT": self.port,
            "APP_LOG_LEVEL": self.log_level,
            "SESSION_COOKIE_SECURE": self.session_cookie_secure,
            "SESSION_COOKIE_SAMESITE": self.session_cookie_samesite,
            "SESSION_COOKIE_HTTPONLY": self.session_cookie_httponly,
            "PERMANENT_SESSION_LIFETIME_MINUTES": self.session_lifetime_minutes,
            "MAX_LOGIN_ATTEMPTS": self.max_login_attempts,
            "LOGIN_LOCKOUT_SECONDS": self.login_lockout_seconds,
            "WTF_CSRF_ENABLED": self.csrf_enabled,
        }


def _build_development_config(database_uri: str) -> AppConfig:
    return AppConfig(
        environment="development",
        secret_key=os.getenv("SECRET_KEY", "dev-secret-key"),
        database_uri=database_uri,
        seed_sample_data=_read_bool_env("SEED_SAMPLE_DATA", True),
        auto_run_migrations=_read_bool_env("AUTO_RUN_MIGRATIONS", True),
        debug=_read_bool_env("APP_DEBUG", True),
        testing=False,
        host=os.getenv("APP_HOST", "127.0.0.1"),
        port=_read_int_env("APP_PORT", 5000),
        log_level=os.getenv("APP_LOG_LEVEL", "DEBUG").upper(),
        session_cookie_secure=_read_bool_env("SESSION_COOKIE_SECURE", False),
        session_cookie_samesite=os.getenv("SESSION_COOKIE_SAMESITE", "Lax"),
        session_cookie_httponly=_read_bool_env(
            "SESSION_COOKIE_HTTPONLY", True),
        session_lifetime_minutes=_read_int_env("SESSION_LIFETIME_MINUTES", 60),
        max_login_attempts=_read_int_env("MAX_LOGIN_ATTEMPTS", 5),
        login_lockout_seconds=_read_int_env("LOGIN_LOCKOUT_SECONDS", 900),
    )


def _build_testing_config(database_uri: str) -> AppConfig:
    return AppConfig(
        environment="testing",
        secret_key=os.getenv("SECRET_KEY", "test-secret-key"),
        database_uri=database_uri,
        seed_sample_data=False,
        auto_run_migrations=_read_bool_env("AUTO_RUN_MIGRATIONS", True),
        debug=False,
        testing=True,
        host=os.getenv("APP_HOST", "127.0.0.1"),
        port=_read_int_env("APP_PORT", 5000),
        log_level=os.getenv("APP_LOG_LEVEL", "WARNING").upper(),
        session_cookie_secure=False,
        session_cookie_samesite=os.getenv("SESSION_COOKIE_SAMESITE", "Lax"),
        session_cookie_httponly=_read_bool_env(
            "SESSION_COOKIE_HTTPONLY", True),
        session_lifetime_minutes=_read_int_env("SESSION_LIFETIME_MINUTES", 60),
        max_login_attempts=_read_int_env("MAX_LOGIN_ATTEMPTS", 5),
        login_lockout_seconds=_read_int_env("LOGIN_LOCKOUT_SECONDS", 900),
    )


def _build_production_config(database_uri: str) -> AppConfig:
    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        raise RuntimeError(
            "SECRET_KEY environment variable is required when APP_ENV=production."
        )
    return AppConfig(
        environment="production",
        secret_key=secret_key,
        database_uri=database_uri,
        seed_sample_data=False,
        auto_run_migrations=False,
        debug=False,
        testing=False,
        host=os.getenv("APP_HOST", "127.0.0.1"),
        port=_read_int_env("APP_PORT", 5000),
        log_level=os.getenv("APP_LOG_LEVEL", "INFO").upper(),
        session_cookie_secure=_read_bool_env("SESSION_COOKIE_SECURE", True),
        session_cookie_samesite=os.getenv("SESSION_COOKIE_SAMESITE", "Lax"),
        session_cookie_httponly=_read_bool_env(
            "SESSION_COOKIE_HTTPONLY", True),
        session_lifetime_minutes=_read_int_env("SESSION_LIFETIME_MINUTES", 60),
        max_login_attempts=_read_int_env("MAX_LOGIN_ATTEMPTS", 5),
        login_lockout_seconds=_read_int_env("LOGIN_LOCKOUT_SECONDS", 900),
    )


def load_config(environment: str | None = None) -> AppConfig:
    current_environment = (
        environment
        or os.getenv("APP_ENV")
        or os.getenv("FLASK_ENV")
        or "development"
    ).strip().lower()

    database_uri = os.getenv("DATABASE_URL", "sqlite:///business_os.db")

    if current_environment == "production":
        return _build_production_config(database_uri)

    if current_environment == "testing":
        return _build_testing_config(database_uri)

    return _build_development_config(database_uri)
