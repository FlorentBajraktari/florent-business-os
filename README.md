# Florent Business OS

Florent Business OS is a server-rendered Flask business application for small companies. It includes CRM, offers, invoices, a dashboard, and an offer email generator, and it has been incrementally refactored into a clean-architecture style codebase with tests, migrations, security hardening, and operational documentation.

## Current State

The project currently includes:

- admin login for a single trusted operator
- CRM client management
- offer creation, editing, deletion, and validation
- invoice conversion from offers
- dashboard statistics and recent activity
- offer email template generation
- environment-based runtime configuration
- CSRF protection for all state-changing forms
- centralized logging and simple error handling
- Flask-Migrate / Alembic database migrations
- session hardening and temporary login throttling
- rollback safety for repository write failures
- workspace-local pytest stabilization

Latest verified test result:

- `31 passed`

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-WTF
- Flask-Migrate / Alembic
- SQLite
- Bootstrap 5
- pytest

## Architecture

The application now follows an incremental clean architecture / ports-and-adapters structure.

- `presentation/web/`: Flask routes and template orchestration
- `application/`: use cases
- `domain/`: entities and business rules
- `infrastructure/`: repositories, security services, persistence helpers
- `bootstrap/`: composition root, runtime wiring, logging, migrations

Implemented slices:

- `auth`
- `crm`
- `offers`
- `invoices`
- `dashboard`
- `email`

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full architecture guide.

## Project Structure

```text
business_os/
├── app.py
├── conftest.py
├── config.py
├── models.py
├── run.py
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
├── RELEASE_REVIEW.md
├── FIX_PLAN.md
├── IMPLEMENTATION_STATUS.md
├── bootstrap/
├── domain/
├── application/
├── infrastructure/
├── presentation/
├── migrations/
├── templates/
├── static/
├── tests/
└── sitecustomize.py
```

## Local Setup

1. Open a terminal in the `business_os` folder.
2. Create and activate a virtual environment if you want.
3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Start the application.

```bash
python run.py
```

5. Open `http://127.0.0.1:5000`.

Local development defaults:

- no environment variables are required
- a development fallback `SECRET_KEY` is used locally
- sample data is enabled by default
- debug mode is enabled only in development by default
- migrations auto-apply in development by default

## Development Login

- Username: `admin`
- Password: `admin123`

This seeded login is for local development only and must not be used as a production pattern.

## Sample Data

In local development, the app seeds:

- 1 admin user
- 3 sample clients
- 2 sample offers
- 1 sample invoice

Production must not seed sample data or a default admin.

## Environment Configuration

The runtime mode is selected with `APP_ENV`.

- `development` or unset:
    - uses a local fallback `SECRET_KEY`
    - enables sample data by default
    - enables debug mode by default
    - auto-runs migrations by default
- `testing`:
    - disables sample data
    - disables debug mode
    - can auto-run migrations for isolated test databases
- `production`:
    - requires `SECRET_KEY`
    - disables sample data
    - disables debug mode by default
    - does not auto-run migrations by default

Supported environment variables:

- `APP_ENV`
- `SECRET_KEY`
- `DATABASE_URL`
- `SEED_SAMPLE_DATA`
- `APP_DEBUG`
- `APP_HOST`
- `APP_PORT`
- `APP_LOG_LEVEL`
- `AUTO_RUN_MIGRATIONS`
- `SESSION_COOKIE_SECURE`
- `SESSION_COOKIE_SAMESITE`
- `SESSION_COOKIE_HTTPONLY`
- `SESSION_LIFETIME_MINUTES`
- `MAX_LOGIN_ATTEMPTS`
- `LOGIN_LOCKOUT_SECONDS`

## Security And Runtime Behavior

Implemented hardening includes:

- CSRF protection on all state-changing form posts
- secure session policy options through configuration
- `HttpOnly` session cookies
- `SameSite=Lax` by default
- secure cookies by default in production
- permanent session lifetime control
- temporary lockout after repeated failed login attempts
- centralized logging and generic user-facing error pages

Current auth model is still intentionally simple:

- single admin user model
- no roles or permissions yet
- suitable for controlled single-admin deployment, not multi-user authorization

Operational note:

- login throttling is currently in-memory, so multi-instance deployments should move that state to shared infrastructure such as Redis

## Database Migrations

The project now uses Flask-Migrate and Alembic.

- production schema lifecycle should use migrations
- startup no longer relies on `db.create_all()` for production behavior
- local development auto-runs `db upgrade` by default
- legacy local SQLite databases with baseline tables are adopted safely by stamping the current migration head instead of recreating tables

Common commands:

```powershell
flask --app app:create_app db upgrade
```

```powershell
flask --app app:create_app db migrate -m "Describe schema change"
```

```powershell
flask --app app:create_app db downgrade
```

Recommended workflow:

1. Update SQLAlchemy models.
2. Generate a migration.
3. Review the migration file.
4. Apply the migration.
5. Run the test suite.

## Testing

The repository includes:

- route and flow tests for auth, CRM, offers, invoices, dashboard, and email generation
- configuration and migration adoption tests
- error-handling tests
- repository rollback regression tests

Recommended command:

```powershell
pytest
```

The workspace includes `sitecustomize.py` to disable third-party pytest plugin auto-loading by default for more reproducible local runs.

## Production Operations

Recommended production workflow:

1. Set production environment variables.
2. Run database migrations explicitly.
3. Start the app behind a production WSGI server.
4. Verify logging, session policy, and admin bootstrap behavior.

Example preparation in PowerShell:

```powershell
$env:APP_ENV = "production"
$env:SECRET_KEY = "replace-with-a-real-secret"
$env:SESSION_COOKIE_SECURE = "true"
flask --app app:create_app db upgrade
```

Example production app startup:

```powershell
$env:APP_ENV = "production"
$env:SECRET_KEY = "replace-with-a-real-secret"
python run.py
```

## Documentation

Supporting project documents:

- [ARCHITECTURE.md](ARCHITECTURE.md): current architecture and layering
- [RELEASE_REVIEW.md](RELEASE_REVIEW.md): release-candidate review and updated release view
- [FIX_PLAN.md](FIX_PLAN.md): prioritized fix plan with status markers
- [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md): completion summary and remaining work

## Remaining Long-Term Work

Release-blocking and beta-blocking items are implemented, but some long-term engineering improvements remain:

- refactor centralized ORM model ownership in `models.py`
- simplify the growing composition root
- evolve invoice numbering beyond simple database-identity formatting
- tune performance further if scale requires it
- add a full multi-user authorization model if the product scope expands
