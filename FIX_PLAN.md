# Fix Plan

Date: 2026-07-02
Source: [RELEASE_REVIEW.md](RELEASE_REVIEW.md)
Purpose: convert the release review into a prioritized implementation plan

Implementation status legend:

- `Done`: implemented in the codebase
- `Partial`: partly addressed, but further work is still justified
- `Not Done`: intentionally left for later

This plan groups issues into three buckets:

1. Must fix before production
2. Should fix before beta users
3. Can fix later

The priorities below assume:

- the application may eventually be exposed to real users
- production means internet-facing or business-critical use
- beta means limited internal or invited user usage with some real data risk

## 1. Must Fix Before Production

## 1.1 Remove hardcoded secrets and default admin seeding from production behavior

Status: `Done`

- Short explanation:
  - `SECRET_KEY` is hardcoded and the app seeds a known default admin credential. This is the most serious security gap in the codebase.
- Files likely affected:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [infrastructure/persistence/seeding.py](infrastructure/persistence/seeding.py)
  - [README.md](README.md)
  - [ARCHITECTURE.md](ARCHITECTURE.md)
  - possibly a new configuration module such as `config.py`
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 1.2 Add CSRF protection for all state-changing forms

Status: `Done`

- Short explanation:
  - all POST-based create, update, delete, and conversion flows are vulnerable to CSRF today.
- Files likely affected:
  - [presentation/web/auth.py](presentation/web/auth.py)
  - [presentation/web/crm.py](presentation/web/crm.py)
  - [presentation/web/offers.py](presentation/web/offers.py)
  - [presentation/web/invoices.py](presentation/web/invoices.py)
  - [templates/login.html](templates/login.html)
  - [templates/clients/form.html](templates/clients/form.html)
  - [templates/clients/list.html](templates/clients/list.html)
  - [templates/offers/form.html](templates/offers/form.html)
  - [templates/offers/list.html](templates/offers/list.html)
  - any new form helper or Flask-WTF integration file
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 1.3 Replace development runtime assumptions with production-safe configuration

Status: `Done`

- Short explanation:
  - the project still assumes debug-style local execution and lacks a clear dev/test/prod configuration model.
- Files likely affected:
  - [run.py](run.py)
  - [app.py](app.py)
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [README.md](README.md)
  - possibly a new `config.py`
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 1.4 Add structured logging and centralized error handling

Status: `Done`

- Short explanation:
  - production incidents will be difficult to diagnose because there is no application logging and no consistent exception handling strategy.
- Files likely affected:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [presentation/web/auth.py](presentation/web/auth.py)
  - [presentation/web/crm.py](presentation/web/crm.py)
  - [presentation/web/offers.py](presentation/web/offers.py)
  - [presentation/web/invoices.py](presentation/web/invoices.py)
  - [routes.py](routes.py)
  - possibly a new logging/config module
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 1.5 Add database migrations

Status: `Done`

- Short explanation:
  - `db.create_all()` is not a safe schema lifecycle strategy for production.
- Files likely affected:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [models.py](models.py)
  - [requirements.txt](requirements.txt)
  - [README.md](README.md)
  - migration tool files such as `migrations/` and migration config
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 1.6 Harden session and authentication behavior

Status: `Done`

- Short explanation:
  - login is intentionally simple, but session cookie flags, login throttling, and session lifetime are not production-safe yet.
- Files likely affected:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [presentation/web/auth.py](presentation/web/auth.py)
  - [tests/test_auth.py](tests/test_auth.py)
  - [README.md](README.md)
  - possibly a new auth policy or configuration module
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium to High

## 1.7 Expand tests for security-critical and remaining operational paths

Status: `Done`

- Short explanation:
  - the test suite is now real and valuable, but not yet sufficient for a production release.
- Files likely affected:
  - [tests/test_auth.py](tests/test_auth.py)
  - [tests/test_crm.py](tests/test_crm.py)
  - [tests/test_offers.py](tests/test_offers.py)
  - [tests/test_invoices.py](tests/test_invoices.py)
  - [tests/conftest.py](tests/conftest.py)
  - new test files for dashboard, error handling, seeding policy, and security behavior
- Implementation risk:
  - Low
- Estimated difficulty:
  - Medium

## 1.8 Improve production and operational documentation

Status: `Done`

- Short explanation:
  - the documentation is strong on architecture but incomplete for safe deployment and operational usage.
- Files likely affected:
  - [README.md](README.md)
  - [ARCHITECTURE.md](ARCHITECTURE.md)
  - possibly new ops/deployment docs
- Implementation risk:
  - Low
- Estimated difficulty:
  - Low to Medium

## 2. Should Fix Before Beta Users

## 2.1 Migrate dashboard out of the legacy route module

Status: `Done`

- Short explanation:
  - dashboard remains a direct Flask + ORM implementation in [routes.py](routes.py), which keeps the codebase hybrid.
- Files likely affected:
  - [routes.py](routes.py)
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [templates/dashboard.html](templates/dashboard.html)
  - new files under `domain/dashboard/`, `application/dashboard/`, `infrastructure/dashboard/`, and `presentation/web/dashboard.py`
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 2.2 Migrate the offer email generator into a clean slice

Status: `Done`

- Short explanation:
  - this is the last major legacy behavior in [routes.py](routes.py) and keeps the presentation/application split incomplete.
- Files likely affected:
  - [routes.py](routes.py)
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [templates/email_template.html](templates/email_template.html)
  - [templates/partials/offer_email.txt](templates/partials/offer_email.txt)
  - new files under `domain/email/` or `domain/offers/`, `application/...`, `presentation/web/...`
- Implementation risk:
  - Low to Medium
- Estimated difficulty:
  - Medium

## 2.3 Add centralized rollback safety for failed write operations

Status: `Done`

- Short explanation:
  - write paths commit successfully today, but failure rollback policy is not explicit and operational failure handling is still thin.
- Files likely affected:
  - [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py)
  - [infrastructure/offers/offer_repository.py](infrastructure/offers/offer_repository.py)
  - [infrastructure/invoices/invoice_repository.py](infrastructure/invoices/invoice_repository.py)
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - relevant tests
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 2.4 Add authorization strategy documentation or design for multi-user expansion

Status: `Done`

- Short explanation:
  - the app currently assumes a single trusted admin, which is fine for MVP, but beta users often trigger the first real authorization questions.
- Files likely affected:
  - [ARCHITECTURE.md](ARCHITECTURE.md)
  - [README.md](README.md)
  - [presentation/web/auth.py](presentation/web/auth.py)
  - possibly new domain/application auth files if roles are introduced
- Implementation risk:
  - Low if documentation-only, High if role-based auth is implemented
- Estimated difficulty:
  - Low to High depending on scope

## 2.5 Stabilize test execution in a controlled environment

Status: `Done`

- Short explanation:
  - successful local testing currently depends on disabling globally auto-loaded pytest plugins in the shell environment.
- Files likely affected:
  - [pytest.ini](pytest.ini)
  - [README.md](README.md)
  - possibly CI config files or local environment docs
- Implementation risk:
  - Low
- Estimated difficulty:
  - Low to Medium

## 3. Can Fix Later

## 3.1 Refactor global ORM model centralization

Status: `Not Done`

- Short explanation:
  - [models.py](models.py) still acts as the single persistence hub for the whole application. This is acceptable now, but less ideal long term.
- Files likely affected:
  - [models.py](models.py)
  - repositories under [infrastructure](infrastructure)
  - tests and import paths across the app
- Implementation risk:
  - High
- Estimated difficulty:
  - High

## 3.2 Improve composition root ergonomics

Status: `Not Done`

- Short explanation:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py) is explicit and correct, but it is becoming verbose as more slices are added.
- Files likely affected:
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - possibly new provider/helper modules under `bootstrap/`
- Implementation risk:
  - Low
- Estimated difficulty:
  - Low to Medium

## 3.3 Evolve invoice numbering beyond database identity formatting

Status: `Not Done`

- Short explanation:
  - the current number generator abstraction is good, but still simplistic if future accounting rules become more complex.
- Files likely affected:
  - [infrastructure/invoices/number_generator.py](infrastructure/invoices/number_generator.py)
  - [infrastructure/invoices/invoice_repository.py](infrastructure/invoices/invoice_repository.py)
  - [application/invoices/ports.py](application/invoices/ports.py) if the abstraction grows
  - relevant tests
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 3.4 Optimize query shaping and eager loading where needed

Status: `Partial`

- Short explanation:
  - current performance is acceptable for MVP scale, but future data growth may expose inefficiencies.
- Files likely affected:
  - [routes.py](routes.py)
  - [infrastructure/offers/offer_repository.py](infrastructure/offers/offer_repository.py)
  - [infrastructure/invoices/invoice_repository.py](infrastructure/invoices/invoice_repository.py)
  - future dashboard infrastructure
- Implementation risk:
  - Medium
- Estimated difficulty:
  - Medium

## 3.5 Clean up naming inconsistencies between legacy and migrated surfaces

Status: `Partial`

- Short explanation:
  - naming is mostly good, but `routes.py` vs `register_*_routes` and domain names vs ORM names still create some transitional noise.
- Files likely affected:
  - [routes.py](routes.py)
  - [bootstrap/app_factory.py](bootstrap/app_factory.py)
  - [ARCHITECTURE.md](ARCHITECTURE.md)
  - potentially broader import paths later
- Implementation risk:
  - Low
- Estimated difficulty:
  - Low

## Recommended Execution Order

The recommended order of implementation is:

1. Secrets and production config
2. CSRF protection
3. Session/auth hardening
4. Structured logging and centralized error handling
5. Database migrations
6. Production and ops documentation
7. Expand tests for production-critical paths
8. Migrate dashboard
9. Migrate offer email generator
10. Clean up remaining architectural debt

## Notes

- The current codebase is already strong for an MVP and learning project.
- The most urgent issues are operational security and production lifecycle gaps, not feature architecture.
- The existing clean architecture migration should continue, but only after the pre-production risk items are handled.