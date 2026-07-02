# Architecture Guide

This document is the official architecture guide for Business OS.

It explains how the project is structured today, why it is structured this way, and how future modules should be added.

## Goals

The architecture is designed to achieve these goals:

- keep business rules separate from Flask and SQLAlchemy
- allow the application to grow module by module without rewriting everything
- preserve working features while refactoring incrementally
- make each feature testable with a narrow scope
- make future changes safer by reducing coupling between web, business, and persistence concerns

This is an incremental clean architecture, not a full rewrite.

Current status:

- `auth` follows the clean architecture pattern
- `crm` follows the clean architecture pattern
- `offers` follows the clean architecture pattern for list, create, edit, and delete
- `invoices` follows the clean architecture pattern for conversion, list, and detail flow
- `dashboard` follows the clean architecture pattern
- `offer email generation` follows the clean architecture pattern

## Overall Architecture Diagram

```mermaid
flowchart LR
    B[Browser]
    P[Presentation Layer\nFlask routes and templates]
    A[Application Layer\nUse cases]
    D[Domain Layer\nEntities and business rules]
    I[Infrastructure Layer\nRepositories and adapters]
    DB[(SQLite Database)]

    B --> P
    P --> A
    A --> D
    A --> I
    I --> DB
    DB --> I
    I --> A
    A --> P
    P --> B
```

Alternative ASCII view:

```text
Browser
  -> Flask route in presentation/web
  -> application use case
  -> domain entities and rules
  -> infrastructure repository/adapters
  -> SQLAlchemy / SQLite
  -> back up the same chain to HTML response
```

## Current Folder Structure

```text
business_os/
├── config.py
├── app.py
├── run.py
├── routes.py
├── models.py
├── bootstrap/
│   └── app_factory.py
├── domain/
│   ├── auth/
│   ├── crm/
│   ├── dashboard/
│   ├── email/
│   ├── invoices/
│   └── offers/
├── application/
│   ├── auth/
│   ├── crm/
│   ├── dashboard/
│   ├── email/
│   ├── invoices/
│   └── offers/
├── infrastructure/
│   ├── auth/
│   ├── crm/
│   ├── dashboard/
│   ├── email/
│   ├── invoices/
│   ├── offers/
│   ├── persistence/
│   └── security/
├── presentation/
│   └── web/
├── tests/
├── templates/
├── static/
└── instance/
```

## Folder Responsibilities

### `run.py`

- development entry point
- starts the Flask app locally with `python run.py`
- reads host, port, and debug behavior from explicit runtime configuration

### `config.py`

- environment-based application configuration
- keeps local development simple while enforcing safer production behavior
- controls runtime concerns such as `SECRET_KEY`, database URI, migration policy, session policy, debug mode, host, port, and whether sample data is seeded

### `app.py`

- compatibility wrapper around the real app factory
- keeps imports stable while the architecture evolves

### `bootstrap/`

- composition root of the application
- wires concrete dependencies into use cases and route registration
- creates the Flask app and configures template/static paths
- applies environment-based configuration before dependency wiring
- configures application logging and centralized error handling at startup
- initializes the migration subsystem and can auto-apply upgrades outside production

Example:

- [bootstrap/app_factory.py](bootstrap/app_factory.py) builds `AuthenticateUserUseCase`, `ListClientsUseCase`, `ListOffersUseCase`, `ListInvoicesUseCase`, and injects SQLAlchemy-backed repositories into them

### `domain/`

- contains business-facing objects with no Flask dependency
- expresses core concepts and rules
- should remain stable when frameworks change

Examples:

- [domain/auth/entities.py](domain/auth/entities.py) defines authenticated user data
- [domain/crm/entities.py](domain/crm/entities.py) defines `Client` and `ClientInput`
- [domain/offers/entities.py](domain/offers/entities.py) defines `Offer`, `OfferInput`, and the total calculation rule
- [domain/invoices/entities.py](domain/invoices/entities.py) defines invoice read models and the offer-to-invoice conversion source model

### `application/`

- contains use cases
- orchestrates feature behavior
- depends on abstractions, not on Flask or SQLAlchemy

Examples:

- [application/auth/use_cases.py](application/auth/use_cases.py) authenticates users
- [application/crm/use_cases.py](application/crm/use_cases.py) handles client CRUD operations
- [application/offers/use_cases.py](application/offers/use_cases.py) handles offer CRUD operations and normalizes input state
- [application/invoices/use_cases.py](application/invoices/use_cases.py) handles invoice conversion and invoice read flows
- [application/dashboard/use_cases.py](application/dashboard/use_cases.py) builds the dashboard view model
- [application/email/use_cases.py](application/email/use_cases.py) loads offer email context

### `infrastructure/`

- contains framework-specific implementations
- adapts SQLAlchemy, password hashing, and seeding to the application layer
- should be replaceable without changing business use cases

Examples:

- [infrastructure/auth/user_repository.py](infrastructure/auth/user_repository.py) reads users from SQLAlchemy
- [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py) persists clients
- [infrastructure/dashboard/repository.py](infrastructure/dashboard/repository.py) queries dashboard aggregates and recent activity
- [infrastructure/email/offer_email_repository.py](infrastructure/email/offer_email_repository.py) loads the offer and client context for email generation
- [infrastructure/offers/offer_repository.py](infrastructure/offers/offer_repository.py) persists offers
- [infrastructure/invoices/invoice_repository.py](infrastructure/invoices/invoice_repository.py) persists invoices and performs atomic offer-to-invoice conversion writes
- [infrastructure/invoices/number_generator.py](infrastructure/invoices/number_generator.py) isolates invoice number formatting from the application layer
- [infrastructure/security/password_service.py](infrastructure/security/password_service.py) verifies passwords using Werkzeug
- [infrastructure/security/login_attempt_service.py](infrastructure/security/login_attempt_service.py) applies temporary login throttling for repeated failed attempts
- [infrastructure/persistence/transaction.py](infrastructure/persistence/transaction.py) centralizes rollback-on-failure behavior for repository writes
- [infrastructure/persistence/seeding.py](infrastructure/persistence/seeding.py) seeds development startup data when enabled by configuration

### `presentation/web/`

- contains Flask route registration and web request handling
- converts HTTP form input into application inputs
- renders templates and chooses redirects, flashes, and status behavior
- should stay thin
- all POST routes are protected by app-level CSRF middleware and corresponding template tokens

User-facing errors are intentionally simple and are rendered through centralized app-level handlers rather than per-route exception pages.

Examples:

- [presentation/web/auth.py](presentation/web/auth.py) manages login/logout and session checks
- [presentation/web/crm.py](presentation/web/crm.py) handles client pages without embedding persistence logic
- [presentation/web/dashboard.py](presentation/web/dashboard.py) handles the dashboard page without direct ORM queries
- [presentation/web/offer_email.py](presentation/web/offer_email.py) handles the offer email template page
- [presentation/web/offers.py](presentation/web/offers.py) handles offer CRUD pages and delegates business work to use cases
- [presentation/web/invoices.py](presentation/web/invoices.py) handles invoice conversion and invoice read pages

### `tests/`

- automated regression tests for the migrated slices
- captures login, CRM, offers, and invoice flows as project artifacts
- includes dashboard, email template, error handling, configuration, and rollback regression coverage

### `templates/`

- server-rendered HTML views using Jinja2
- should remain presentation-only
- should not contain business logic beyond display decisions

### `static/`

- CSS and other frontend assets

### `models.py`

- current SQLAlchemy ORM models and relationships
- acts as the persistence model layer during the transition
- still shared by repositories and some legacy routes

### `routes.py`

- legacy route module still containing unmigrated slices
- current state: compatibility placeholder only
- no user-facing route logic should be added here going forward

## Data Flow

This is the standard request flow in the current architecture.

### Browser to database and back

1. The browser sends an HTTP request.
2. A Flask route in `presentation/web` receives it.
3. The route extracts request data and creates an input object.
4. The route calls an application use case.
5. The use case applies orchestration and business decisions.
6. The use case calls a repository or service port.
7. An infrastructure adapter implements that port using SQLAlchemy or another library.
8. The adapter reads or writes the SQLite database.
9. Data comes back through the same chain.
10. The route renders HTML or redirects.

For state-changing requests, the browser must also submit a valid CSRF token with the form.

### Example: creating a client

1. Browser submits `POST /clients/new`
2. [presentation/web/crm.py](presentation/web/crm.py) reads form values
3. It builds `ClientInput`
4. It calls `CreateClientUseCase`
5. `CreateClientUseCase` delegates to the client repository contract
6. [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py) creates a SQLAlchemy `Client` model and commits it
7. The route flashes `Client created.` and redirects back to `/clients`

### Example: creating an offer

1. Browser submits `POST /offers/new`
2. [presentation/web/offers.py](presentation/web/offers.py) parses the form into `OfferInput`
3. `CreateOfferUseCase` normalizes the offer status
4. The repository calculates and stores the total using the domain rule on `OfferInput`
5. The route redirects back to `/offers`

## Configuration and Seeding Policy

The runtime configuration is now environment-based.

- development:
  - uses a fallback development secret key when none is provided
  - keeps sample data seeding enabled by default for convenience
  - auto-runs migrations by default to keep local startup simple
  - enables debug mode by default for local work
- testing:
  - disables sample data seeding by default
  - can auto-run migrations for isolated test databases
  - disables debug mode and marks the Flask app as testing
- production:
  - requires `SECRET_KEY` from the environment
  - disables sample data seeding and default admin creation by default
  - does not auto-run migrations on startup
  - disables debug mode by default even if a debug-like environment variable is set

This keeps local startup simple while removing unsafe default admin and secret behavior from production execution.

## Session And Authentication Policy

Authentication is still intentionally simple, but the runtime now applies a clearer session and login policy.

- sessions are permanent and expire through configured lifetime settings
- session cookies default to `HttpOnly`
- session cookies default to `SameSite=Lax`
- production defaults session cookies to secure-only
- repeated failed logins are temporarily blocked through an application-level limiter

Authorization is still a single-admin model. Role-based authorization is not implemented yet and should be added only if multi-user access becomes a real requirement.

## Database Migration Strategy

Schema lifecycle now uses Flask-Migrate and Alembic.

- model changes should produce versioned migration files
- production schema changes should be applied with `db upgrade`
- application startup no longer depends on `db.create_all()` for production use

This keeps schema evolution explicit and reviewable while preserving a simple development experience.

## Logging And Error Handling

Application logging is configured during bootstrap.

- development defaults to `DEBUG`
- testing defaults to `WARNING`
- production defaults to `INFO`

Centralized Flask error handlers are registered for common HTTP and request-level failures.

- `400`
- `403`
- `404`
- `405`
- unhandled exceptions mapped to `500`

Unexpected exceptions are logged at the application boundary and return a generic error page so user-facing behavior stays simple and consistent.

## Test Environment Stability

The repository includes workspace-local test stabilizers so test execution is less dependent on machine-specific Python plugin state.

- root [conftest.py](conftest.py) ensures the repository is importable during pytest bootstrap
- [sitecustomize.py](sitecustomize.py) disables third-party pytest plugin auto-loading by default inside this workspace

This reduces local-environment flakiness without changing application behavior.

## Transaction Safety

Repository write paths now use a small shared transaction helper to make rollback behavior explicit for failed commits.

- CRM create/update/delete rolls back failed commits
- Offer create/update/delete rolls back failed commits
- Invoice conversion rolls back failed transactional writes

This complements centralized error handling by making write-failure cleanup deterministic.

## Layer Explanations With Project Examples

## Presentation Layer

The presentation layer is responsible for HTTP and user interaction.

It should answer questions like:

- What route handles this request?
- What template should be rendered?
- Should the response be a redirect, a page, or a 404?

It should not answer questions like:

- How is an offer total calculated?
- How do we persist a client?
- How do we authenticate a password hash?

Project examples:

- [presentation/web/auth.py](presentation/web/auth.py)
- [presentation/web/crm.py](presentation/web/crm.py)
- [presentation/web/offers.py](presentation/web/offers.py)
- [presentation/web/invoices.py](presentation/web/invoices.py)

## Application Layer

The application layer coordinates use cases.

It represents the verbs of the business:

- authenticate user
- list clients
- create client
- update offer
- delete offer
- convert offer to invoice
- view invoice details

Project examples:

- [application/auth/use_cases.py](application/auth/use_cases.py)
- [application/crm/use_cases.py](application/crm/use_cases.py)
- [application/offers/use_cases.py](application/offers/use_cases.py)

This layer is where feature workflows live.

## Domain Layer

The domain layer holds business concepts and rules.

In this project, it currently uses lightweight dataclasses rather than rich aggregates. That is acceptable at this stage because the business logic is still simple.

Project examples:

- `OfferInput.total()` in [domain/offers/entities.py](domain/offers/entities.py) expresses the VAT total calculation rule
- `ClientInput` in [domain/crm/entities.py](domain/crm/entities.py) captures the client data required by the application layer

As the project grows, this layer is where richer rules should move first.

## Infrastructure Layer

The infrastructure layer implements the technical details the application depends on.

Project examples:

- SQLAlchemy repositories
- password verification with Werkzeug
- database seeding
- invoice number generation adapter

This lets the application say `I need a client repository` without caring whether the repository is backed by SQLite, PostgreSQL, or an API.

## Bootstrap Layer

The bootstrap layer is where all pieces are assembled.

Project example:

- [bootstrap/app_factory.py](bootstrap/app_factory.py)

This is the only place that should know the concrete combination of:

- Flask
- SQLAlchemy-backed repositories
- Werkzeug password verification
- route registration

## Design Patterns Currently Used

### 1. App Factory

Used in:

- [bootstrap/app_factory.py](bootstrap/app_factory.py)

Why:

- centralizes app configuration
- supports clean dependency wiring
- avoids global initialization logic scattered across modules

### 2. Composition Root

Used in:

- [bootstrap/app_factory.py](bootstrap/app_factory.py)

Why:

- dependency wiring is concentrated in one place
- object creation is explicit
- future dependency injection becomes easier

### 3. Repository Pattern

Used in:

- [infrastructure/auth/user_repository.py](infrastructure/auth/user_repository.py)
- [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py)
- [infrastructure/offers/offer_repository.py](infrastructure/offers/offer_repository.py)
- [infrastructure/invoices/invoice_repository.py](infrastructure/invoices/invoice_repository.py)

Why:

- hides persistence details from use cases
- keeps SQLAlchemy out of the application layer
- makes storage easier to replace later

### 4. Ports and Adapters

Used in:

- `application/*/ports.py`
- infrastructure implementations of those ports

Why:

- the application layer defines what it needs
- the infrastructure layer decides how to satisfy that need
- dependencies point inward toward business logic

### 5. Use Case Pattern

Used in:

- `application/auth/use_cases.py`
- `application/crm/use_cases.py`
- `application/offers/use_cases.py`
- `application/invoices/use_cases.py`

Why:

- feature behavior is organized by user/business action
- easier to reason about than large service objects or fat route handlers

### 6. Data Transfer Object Style Dataclasses

Used in:

- `domain/*/entities.py`

Why:

- creates stable, explicit shapes passed across layers
- reduces reliance on ORM objects in the presentation layer

### 7. Decorator Pattern

Used in:

- `login_required` in [presentation/web/auth.py](presentation/web/auth.py)

Why:

- keeps access control reusable and consistent across protected routes

## SOLID Principles Currently Applied

### Single Responsibility Principle

Examples:

- [presentation/web/crm.py](presentation/web/crm.py) handles HTTP concerns for CRM
- [application/crm/use_cases.py](application/crm/use_cases.py) handles CRM use-case orchestration
- [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py) handles CRM persistence

Each file has one main reason to change.

### Open/Closed Principle

Examples:

- new repository implementations can be introduced without changing route handlers
- new validation or pricing rules can be added in use cases or domain objects without rewriting Flask plumbing

The system is being structured for extension instead of modification.

### Liskov Substitution Principle

Examples:

- any repository implementation that satisfies the application port can replace the current SQLAlchemy implementation

This matters when moving from SQLite to another backend.

### Interface Segregation Principle

Examples:

- application ports are small and focused per module
- auth, CRM, and offers do not share one giant persistence interface

This avoids accidental coupling between unrelated modules.

### Dependency Inversion Principle

Examples:

- use cases depend on repository protocols, not SQLAlchemy directly
- auth depends on a password service contract, not directly on Werkzeug

This is one of the main reasons the architecture is easier to scale.

## How To Add New Modules In The Future

When adding a new module, follow this sequence.

### Step 1. Define the business capability

Examples:

- invoice creation
- dashboard reporting
- email template generation

Clarify the business verbs before creating files.

### Step 2. Create a domain package

Add:

- `domain/<module>/entities.py`

Put business data structures and pure rules here.

### Step 3. Create application ports and use cases

Add:

- `application/<module>/ports.py`
- `application/<module>/use_cases.py`

Define what the module needs from infrastructure and what actions it supports.

### Step 4. Implement infrastructure adapters

Add:

- `infrastructure/<module>/...`

Implement repositories or gateways against SQLAlchemy, email providers, external APIs, or files.

### Step 5. Add presentation routes

Add:

- `presentation/web/<module>.py`

Keep route handlers thin. They should assemble input, call a use case, and choose the HTTP response.

### Step 6. Register the module in the composition root

Update:

- [bootstrap/app_factory.py](bootstrap/app_factory.py)

Instantiate concrete adapters and pass them into the new route registration function.

### Step 7. Reuse templates and forms carefully

Templates should depend on stable view data and should not require ORM relationships unless the presentation layer deliberately provides them.

### Step 8. Validate the slice before moving on

For each new module, validate:

- route loads
- create/read/update/delete behavior if applicable
- business rule correctness
- integration with adjacent modules only where necessary

## Recommended Module Shape

```text
domain/<module>/
application/<module>/
infrastructure/<module>/
presentation/web/<module>.py
```

This shape should be the default unless there is a strong reason to do otherwise.

## Why This Scales Better Than a Traditional Flask App

A traditional Flask app often grows like this:

- routes contain validation, SQLAlchemy queries, and business rules
- templates become dependent on ORM models everywhere
- shared helpers become large utility files with unclear ownership
- every feature change requires editing the same central route module

That style is fast initially, but it becomes harder to maintain because:

- coupling increases
- testing becomes expensive
- feature boundaries blur
- changing storage or business rules causes ripple effects

This architecture scales better because:

- features are organized by business capability
- business rules live closer to the core and farther from the framework
- dependencies point inward, reducing framework leakage
- each slice can be migrated independently
- the composition root makes object wiring explicit
- repositories isolate persistence choices
- use cases make business behavior discoverable and testable

In practical terms, that means future work such as invoice workflows, analytics, richer pricing rules, or alternative storage can be introduced with less rewriting.

## Transitional Notes

This codebase is currently in a hybrid state.

Already migrated:

- auth
- crm
- offers CRUD
- invoice conversion and invoice read flow

Still legacy or partially legacy:

- dashboard
- offer email template generation

That is intentional. The architecture is being introduced incrementally so the application stays working while it improves.

## Architectural Rules For This Project

Use these as default rules going forward.

1. Do not place business rules directly in Flask routes.
2. Do not let use cases depend directly on SQLAlchemy models.
3. Do not wire concrete dependencies outside `bootstrap/app_factory.py` unless there is a strong reason.
4. Prefer domain dataclasses for cross-layer data transfer.
5. Keep templates presentation-oriented.
6. Add new modules as vertical slices, not as more functions in `routes.py`.
7. Migrate legacy slices one at a time and validate after each migration.

## Project Examples Summary

Authentication example:

- presentation: [presentation/web/auth.py](presentation/web/auth.py)
- application: [application/auth/use_cases.py](application/auth/use_cases.py)
- infrastructure: [infrastructure/auth/user_repository.py](infrastructure/auth/user_repository.py)

CRM example:

- presentation: [presentation/web/crm.py](presentation/web/crm.py)
- application: [application/crm/use_cases.py](application/crm/use_cases.py)
- infrastructure: [infrastructure/crm/client_repository.py](infrastructure/crm/client_repository.py)

Offers example:

- presentation: [presentation/web/offers.py](presentation/web/offers.py)
- application: [application/offers/use_cases.py](application/offers/use_cases.py)
- domain rule: [domain/offers/entities.py](domain/offers/entities.py)
- infrastructure: [infrastructure/offers/offer_repository.py](infrastructure/offers/offer_repository.py)

This guide should be updated whenever a new slice is migrated or a major architectural rule changes.