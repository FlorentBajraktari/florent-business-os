from pathlib import Path
from datetime import timedelta
from typing import Any

from application.auth.use_cases import AuthenticateUserUseCase
from application.crm.use_cases import (
    CreateClientUseCase,
    DeleteClientUseCase,
    GetClientUseCase,
    ListClientsUseCase,
    UpdateClientUseCase,
)
from application.dashboard.use_cases import GetDashboardUseCase
from application.email.use_cases import GetOfferEmailContextUseCase
from application.invoices.use_cases import (
    ConvertOfferToInvoiceUseCase,
    GetInvoiceUseCase,
    ListInvoicesUseCase,
)
from application.offers.use_cases import (
    CreateOfferUseCase,
    DeleteOfferUseCase,
    GetOfferUseCase,
    ListOffersUseCase,
    UpdateOfferUseCase,
)
from flask import Flask
from flask_migrate import Migrate, stamp, upgrade
from sqlalchemy import inspect, text
from flask_wtf.csrf import CSRFProtect

from bootstrap.observability import configure_logging, register_error_handlers
from config import load_config
from infrastructure.auth.user_repository import SqlAlchemyUserRepository
from infrastructure.crm.client_repository import SqlAlchemyClientRepository
from infrastructure.dashboard.repository import SqlAlchemyDashboardRepository
from infrastructure.email.offer_email_repository import SqlAlchemyOfferEmailRepository
from infrastructure.invoices.number_generator import SequentialInvoiceNumberGenerator
from infrastructure.invoices.invoice_repository import SqlAlchemyInvoiceRepository
from infrastructure.offers.offer_repository import SqlAlchemyOfferRepository
from infrastructure.persistence.seeding import seed_sample_data
from infrastructure.security.login_attempt_service import InMemoryLoginAttemptService
from infrastructure.security.password_service import WerkzeugPasswordService
from models import db
from presentation.web.auth import register_auth_routes
from presentation.web.crm import register_crm_routes
from presentation.web.dashboard import register_dashboard_routes
from presentation.web.invoices import register_invoice_routes
from presentation.web.offer_email import register_offer_email_routes
from presentation.web.offers import register_offer_routes


csrf = CSRFProtect()
migrate = Migrate()
LEGACY_SCHEMA_TABLES = frozenset({"user", "client", "offer", "invoice"})


def create_app(
    config: dict[str, Any] | None = None,
    *,
    seed_data: bool | None = None,
) -> Flask:
    project_root = Path(__file__).resolve().parent.parent
    migrations_directory = project_root / "migrations"
    app_config = load_config()
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
    )
    app.config.update(app_config.to_flask_config())
    if config:
        app.config.update(config)

    app.permanent_session_lifetime = timedelta(
        minutes=app.config["PERMANENT_SESSION_LIFETIME_MINUTES"]
    )

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    configure_logging(app)

    authenticate_user = AuthenticateUserUseCase(
        user_repository=SqlAlchemyUserRepository(),
        password_service=WerkzeugPasswordService(),
    )
    login_attempt_service = InMemoryLoginAttemptService(
        max_attempts=app.config["MAX_LOGIN_ATTEMPTS"],
        lockout_seconds=app.config["LOGIN_LOCKOUT_SECONDS"],
    )
    client_repository = SqlAlchemyClientRepository()
    dashboard_repository = SqlAlchemyDashboardRepository()
    offer_email_repository = SqlAlchemyOfferEmailRepository()
    invoice_repository = SqlAlchemyInvoiceRepository(
        invoice_number_generator=SequentialInvoiceNumberGenerator(),
    )
    offer_repository = SqlAlchemyOfferRepository()

    register_auth_routes(app, authenticate_user, login_attempt_service)
    register_dashboard_routes(
        app,
        get_dashboard_use_case=GetDashboardUseCase(dashboard_repository),
    )
    register_crm_routes(
        app,
        list_clients_use_case=ListClientsUseCase(client_repository),
        get_client_use_case=GetClientUseCase(client_repository),
        create_client_use_case=CreateClientUseCase(client_repository),
        update_client_use_case=UpdateClientUseCase(client_repository),
        delete_client_use_case=DeleteClientUseCase(client_repository),
    )
    register_offer_routes(
        app,
        list_offers_use_case=ListOffersUseCase(offer_repository),
        get_offer_use_case=GetOfferUseCase(offer_repository),
        create_offer_use_case=CreateOfferUseCase(
            offer_repository, client_repository),
        update_offer_use_case=UpdateOfferUseCase(
            offer_repository, client_repository),
        delete_offer_use_case=DeleteOfferUseCase(offer_repository),
        list_clients_use_case=ListClientsUseCase(client_repository),
    )
    register_invoice_routes(
        app,
        convert_offer_to_invoice_use_case=ConvertOfferToInvoiceUseCase(
            invoice_repository),
        list_invoices_use_case=ListInvoicesUseCase(invoice_repository),
        get_invoice_use_case=GetInvoiceUseCase(invoice_repository),
    )
    register_offer_email_routes(
        app,
        get_offer_email_context_use_case=GetOfferEmailContextUseCase(
            offer_email_repository),
    )
    register_error_handlers(app)

    with app.app_context():
        if app.config["AUTO_RUN_MIGRATIONS"] and migrations_directory.exists():
            _sync_database_schema(str(migrations_directory))
        should_seed_data = (
            app.config["SEED_SAMPLE_DATA"] if seed_data is None else seed_data
        )
        if should_seed_data:
            seed_sample_data()

    return app


def _sync_database_schema(migrations_directory: str) -> None:
    inspector = inspect(db.engine)
    existing_tables = set(inspector.get_table_names())

    if not existing_tables:
        upgrade(directory=migrations_directory)
        return

    if _should_stamp_legacy_schema(existing_tables):
        stamp(directory=migrations_directory, revision="head")
        return

    upgrade(directory=migrations_directory)


def _should_stamp_legacy_schema(existing_tables: set[str]) -> bool:
    if not LEGACY_SCHEMA_TABLES.issubset(existing_tables):
        return False

    if "alembic_version" not in existing_tables:
        return True

    current_revision = db.session.execute(
        text("SELECT version_num FROM alembic_version LIMIT 1")
    ).scalar()
    return current_revision in (None, "")
