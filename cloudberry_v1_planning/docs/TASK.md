# CloudBerry Python — v1.0.0 Development Tasks

> **Purpose:** Single source of truth for implementation progress.  
> **Release target:** `1.0.0`  
> **Current assessment:** Early prototype / design stage.  
> **Last reviewed:** 2026-12-12

## Status legend

- [x] Implemented **and verified by tests**
- [~] Prototype or code draft exists, but is incomplete or not verified
- [ ] Not implemented
- [!] Blocked / requires an architecture decision

> Do not mark a task `[x]` because code was merely written. It must have automated tests and documented behavior.

## 0. Existing implementation assessment

Based only on the code shown in the planning conversation:

| Area | Current status | Assessment |
|---|---|---|
| `BaseHTTPRequestHandler` demo | [~] | A hard-coded GET response was drafted. It is a learning prototype, not the production server architecture. |
| `HTTPServer` startup | [~] | A basic `start_server()` draft exists; no production lifecycle or concurrency guarantees. |
| `CloudBerry` application class | [~] | Class skeleton exists. Constructor and app lifecycle are incomplete. |
| `endpoint(method, route)` | [~] | Registration was drafted, but the user's pasted version omitted `return decorator`; no verified tests. |
| Route registry | [~] | Dictionary design was drafted; no robust matcher or route validation. |
| Request dispatch | [~] | Dispatch was incomplete in the user's pasted code. |
| 404 / 405 handling | [~] | Suggested in a later example; not confirmed implemented or tested. |
| Request / Response objects | [ ] | Not implemented. |
| Validation | [ ] | Not implemented. |
| Middleware | [ ] | Not implemented. |
| Database / ORM integration | [ ] | Not implemented. |
| Authentication / authorization | [ ] | Not implemented. |
| Structured logging | [ ] | Not implemented. |
| Automated tests / CI | [ ] | Not demonstrated. |
| Packaging / documentation | [ ] | Not demonstrated. |

**Important:** No repository files or runnable project source were available to inspect in this review. This is a conversation-based assessment, not a claim that no code exists elsewhere. Reconcile this table against the actual repository before changing statuses.

## 1. Architecture decisions — do these first

- [ ] **ARCH-001** Adopt ASGI as the production application interface.
- [ ] **ARCH-002** Keep `BaseHTTPRequestHandler` / `HTTPServer` only as an early learning prototype; do not build production features on top of it.
- [ ] **ARCH-003** Integrate with a mature ASGI server (initial target: Uvicorn); CloudBerry owns the application interface, routing and framework behavior.
- [ ] **ARCH-004** Define sync and async endpoint behavior, middleware behavior and dependency lifecycle before implementing them.
- [ ] **ARCH-005** Keep the public route API: `@app.endpoint("GET", "/path")`.
- [ ] **ARCH-006** Define stable public API, error format, security defaults and compatibility policy.
- [ ] **ARCH-007** Use SQLAlchemy 2.x integration for SQL databases; do not attempt to build a full ORM from scratch for v1.0.0.
- [ ] **ARCH-008** Integrate Alembic for schema migrations; do not run destructive migrations automatically at application startup.
- [ ] **ARCH-009** Decide and document supported Python versions and dependency policy.
- [ ] **ARCH-010** Define a threat model and security review checklist before declaring any component production-ready.

## 2. Foundation and application lifecycle

- [ ] **CORE-001** Create `CloudBerry` application object with isolated per-instance state.
- [ ] **CORE-002** Add typed application configuration.
- [ ] **CORE-003** Add startup and shutdown lifecycle hooks using ASGI lifespan.
- [ ] **CORE-004** Add application state container.
- [ ] **CORE-005** Add environment profiles: development, testing and production.
- [ ] **CORE-006** Add deterministic initialization and cleanup order.
- [ ] **CORE-007** Ensure multiple app instances do not share mutable global state.
- [ ] **CORE-008** Add framework version and runtime compatibility checks.

## 3. HTTP protocol and server integration

- [ ] **HTTP-001** Implement ASGI 3 application callable.
- [ ] **HTTP-002** Implement HTTP scope and request event handling according to ASGI.
- [ ] **HTTP-003** Support lifespan startup/shutdown events.
- [ ] **HTTP-004** Integrate Uvicorn as documented production/development server.
- [ ] **HTTP-005** Support sync handlers without blocking the event loop (run in a controlled thread pool).
- [ ] **HTTP-006** Support async handlers natively.
- [ ] **HTTP-007** Handle disconnects, cancellation and client disconnect safely.
- [ ] **HTTP-008** Enforce configurable request-body and header-size limits where supported.
- [ ] **HTTP-009** Add graceful shutdown and resource cleanup.
- [ ] **HTTP-010** Test HTTP behavior with a real ASGI test transport.

## 4. Routing engine

- [ ] **ROUTE-001** Implement `@app.endpoint(method, route)` decorator.
- [ ] **ROUTE-002** Validate method names and normalize methods to uppercase.
- [ ] **ROUTE-003** Validate route syntax at registration time.
- [ ] **ROUTE-004** Detect duplicate method/path registrations.
- [ ] **ROUTE-005** Implement exact route matching.
- [ ] **ROUTE-006** Implement typed or string path parameters, e.g. `/users/{user_id}`.
- [ ] **ROUTE-007** Implement query-string parsing separately from path matching.
- [ ] **ROUTE-008** Implement 404 and 405 responses correctly.
- [ ] **ROUTE-009** Implement `Allow` header for 405 responses.
- [ ] **ROUTE-010** Implement HEAD and OPTIONS behavior.
- [ ] **ROUTE-011** Add route names and reverse URL generation.
- [ ] **ROUTE-012** Add route groups / prefixes.
- [ ] **ROUTE-013** Add route-level middleware and dependencies.
- [ ] **ROUTE-014** Add deterministic route precedence and ambiguity tests.
- [ ] **ROUTE-015** Add route inventory command for CLI.

## 5. Request and response

- [ ] **REQ-001** Create immutable or carefully controlled `Request` abstraction.
- [ ] **REQ-002** Expose method, URL, path, query parameters, path parameters and headers.
- [ ] **REQ-003** Parse JSON with clear malformed-body errors.
- [ ] **REQ-004** Parse URL-encoded forms.
- [ ] **REQ-005** Support multipart form data and uploads through a maintained parser.
- [ ] **REQ-006** Provide cookies API with secure options.
- [ ] **REQ-007** Provide client/proxy information only from explicitly trusted proxy configuration.
- [ ] **REQ-008** Create `Response` abstraction.
- [ ] **REQ-009** Support JSON, text, HTML, bytes, redirects and file responses.
- [ ] **REQ-010** Support status codes and custom headers.
- [ ] **REQ-011** Support streaming responses with correct cleanup.
- [ ] **REQ-012** Prevent unsafe header names/values and response splitting.
- [ ] **REQ-013** Define response serialization rules and reject unsupported return values safely.

## 6. Validation and serialization

- [ ] **VAL-001** Define a consistent validation API for body, query, path, headers and forms.
- [ ] **VAL-002** Integrate a maintained schema-validation library (recommended: Pydantic v2 adapter).
- [ ] **VAL-003** Support required fields, types, constraints, nested models and collections.
- [ ] **VAL-004** Support custom validators and reusable schemas.
- [ ] **VAL-005** Return consistent 422 validation errors without exposing internal data.
- [ ] **VAL-006** Enforce maximum body size, nesting depth, collection size and string length.
- [ ] **VAL-007** Validate data at trust boundaries; do not assume database or internal-service data is always safe.
- [ ] **VAL-008** Separate validation from authorization and business rules.
- [ ] **VAL-009** Prevent mass assignment by requiring explicit writable fields / schemas.
- [ ] **VAL-010** Add fuzz and malformed-input tests.

## 7. Middleware engine

- [ ] **MID-001** Define middleware interface and execution contract.
- [ ] **MID-002** Support sync and async middleware.
- [ ] **MID-003** Support global, router and route-level middleware.
- [ ] **MID-004** Define deterministic middleware order.
- [ ] **MID-005** Ensure exceptions and cancellation pass through middleware predictably.
- [ ] **MID-006** Add request context and request ID propagation.
- [ ] **MID-007** Add CORS middleware with explicit allowlists and safe defaults.
- [ ] **MID-008** Add trusted-host middleware.
- [ ] **MID-009** Add security-header middleware.
- [ ] **MID-010** Add request-size / resource-limit middleware.
- [ ] **MID-011** Add rate-limiting integration with shared storage support; do not rely only on per-process memory in multi-worker deployments.
- [ ] **MID-012** Add access-logging middleware.
- [ ] **MID-013** Test ordering, short-circuiting, error paths and async behavior.

## 8. Database and ORM integration

**v1.0.0 direction:** first-class SQLAlchemy 2.x integration, not a home-grown ORM. Support sync and async engines/sessions where the selected drivers support them.

- [ ] **DB-001** Define database configuration and adapter interface.
- [ ] **DB-002** Integrate SQLAlchemy Core and ORM.
- [ ] **DB-003** Document PostgreSQL, MySQL and SQLite connection support through SQLAlchemy dialects/drivers.
- [ ] **DB-004** Add engine lifecycle tied to application startup/shutdown.
- [ ] **DB-005** Configure connection pool limits, timeout, recycle and pre-ping options.
- [ ] **DB-006** Provide request-scoped session/dependency integration.
- [ ] **DB-007** Ensure sessions are never shared unsafely between concurrent requests/tasks.
- [ ] **DB-008** Provide transaction context with commit on success and rollback on failure, with explicit documented semantics.
- [ ] **DB-009** Ensure sessions/connections are closed/released on every path, including exceptions and cancellation.
- [ ] **DB-010** Support parameterized queries; prohibit unsafe string concatenation patterns in examples and docs.
- [ ] **DB-011** Provide safe database URL/secret configuration; redact credentials from logs and errors.
- [ ] **DB-012** Integrate Alembic migration workflow.
- [ ] **DB-013** Do not run schema migrations automatically in production startup by default.
- [ ] **DB-014** Add health/readiness checks that do not leak database details.
- [ ] **DB-015** Add integration tests for commit, rollback, pool exhaustion, disconnect and cleanup.
- [ ] **DB-016** Document N+1 query awareness, pagination, transaction boundaries and least-privilege DB accounts.
- [ ] **DB-017** Decide whether NoSQL adapter support is post-v1.0.0; do not imply universal database support without tested adapters.

## 9. Security baseline — release blocker

Security is a cross-cutting requirement. Every component above must be reviewed against this checklist.

- [ ] **SEC-001** Threat model covering request parsing, routing, validation, middleware, database, authentication, file handling and logging.
- [ ] **SEC-002** Secure production defaults; debug mode disabled by default outside development.
- [ ] **SEC-003** No secrets, passwords, tokens, cookies, authorization headers or full sensitive request bodies in logs.
- [ ] **SEC-004** Server-side validation, explicit field allowlists and resource limits.
- [ ] **SEC-005** Parameterized database queries and safe ORM usage.
- [ ] **SEC-006** Authentication and authorization are separate; provide extension points and safe integration guidance.
- [ ] **SEC-007** Document object-level and function-level authorization; framework must not imply that valid IDs grant access.
- [ ] **SEC-008** Secure cookie controls: HttpOnly, Secure and SameSite options.
- [ ] **SEC-009** CSRF protection for cookie-authenticated browser flows.
- [ ] **SEC-010** CORS allowlist configuration; never use permissive wildcard credentials.
- [ ] **SEC-011** Trusted proxy configuration; do not trust arbitrary forwarded headers.
- [ ] **SEC-012** File upload size/type/content checks, generated storage names and safe storage guidance.
- [ ] **SEC-013** Rate limits and bounded resource consumption.
- [ ] **SEC-014** Safe error responses; stack traces only in development.
- [ ] **SEC-015** Dependency vulnerability scanning and upgrade policy.
- [ ] **SEC-016** Security tests for injection, path traversal, mass assignment, IDOR/BOLA patterns, auth bypass, oversized payloads and malformed headers.
- [ ] **SEC-017** Security review before release; unresolved critical/high findings block release.

## 10. Authentication and authorization

- [ ] **AUTH-001** Define authentication backend/provider interface.
- [ ] **AUTH-002** Support integration with established session and token libraries.
- [ ] **AUTH-003** Provide secure password-hashing integration guidance; never implement custom password cryptography.
- [ ] **AUTH-004** Provide bearer-token authentication integration.
- [ ] **AUTH-005** Provide role/permission authorization primitives or extension points.
- [ ] **AUTH-006** Provide route-level authentication/authorization dependencies.
- [ ] **AUTH-007** Add CSRF protection for cookie-based authentication.
- [ ] **AUTH-008** Add tests for unauthorized, forbidden, expired and malformed credentials.
- [ ] **AUTH-009** Document object-level authorization responsibility in application code.

## 11. Logging, observability and health

- [ ] **LOG-001** Build one centralized logging subsystem using Python's standard logging integration.
- [ ] **LOG-002** Provide readable colored console output in development (optional color dependency).
- [ ] **LOG-003** Provide structured JSON logs for production.
- [ ] **LOG-004** Provide levels: DEBUG, INFO, WARNING, ERROR and CRITICAL.
- [ ] **LOG-005** Include timestamp, level, logger, message, request ID and safe context.
- [ ] **LOG-006** Add request access logs with method, path template, status and duration.
- [ ] **LOG-007** Redact secrets, credentials, tokens, cookies and sensitive query values.
- [ ] **LOG-008** Sanitize untrusted log values to prevent log injection.
- [ ] **LOG-009** Avoid logging request bodies by default.
- [ ] **LOG-010** Ensure logging failure does not expose secrets or crash ordinary request handling.
- [ ] **LOG-011** Add exception logging with tracebacks only in trusted logs, not client responses.
- [ ] **LOG-012** Add health and readiness endpoint helpers.
- [ ] **LOG-013** Add metrics/tracing integration hooks; dashboard UI is explicitly out of v1.0.0 scope.

## 12. Other framework capabilities

- [ ] **EXT-001** Dependency injection container with request-scoped cleanup.
- [ ] **EXT-002** Background task interface; clearly document that in-process tasks are not durable.
- [ ] **EXT-003** Secure file upload/download utilities.
- [ ] **EXT-004** WebSocket support only if ASGI HTTP core and lifecycle are stable.
- [ ] **EXT-005** Plugin/extension interface with version compatibility checks.
- [ ] **EXT-006** CLI: version, dev, run, routes and check.
- [ ] **EXT-007** OpenAPI schema generation and API docs integration.
- [ ] **EXT-008** Test client and dependency overrides.

## 13. Quality, packaging and release

- [ ] **QA-001** Unit tests for every core public API.
- [ ] **QA-002** Integration tests for ASGI, database and middleware.
- [ ] **QA-003** Security regression tests.
- [ ] **QA-004** Type checking and linting in CI.
- [ ] **QA-005** Supported Python version matrix in CI.
- [ ] **QA-006** Coverage thresholds for core modules; coverage is not a substitute for meaningful tests.
- [ ] **QA-007** Load/concurrency tests and reproducible benchmarks.
- [ ] **QA-008** Build source distribution and wheel using modern `pyproject.toml` packaging.
- [ ] **QA-009** Test clean installation in a fresh virtual environment.
- [ ] **QA-010** Test PyPI release workflow before production PyPI release.
- [ ] **QA-011** Add LICENSE, CHANGELOG, CONTRIBUTING and security reporting policy.
- [ ] **QA-012** Publish stable API docs and migration policy.
- [ ] **QA-013** Verify examples from a clean checkout.

## 14. v1.0.0 release gate

Do not release `1.0.0` until:

- [ ] All v1.0.0 committed tasks are complete or explicitly removed from scope.
- [ ] No critical/high security issue remains open.
- [ ] HTTP, routing, request/response and middleware conformance tests pass.
- [ ] Database session lifecycle, transaction rollback and cleanup tests pass.
- [ ] Production ASGI deployment works with documented settings.
- [ ] Logs are useful, structured and secret-safe.
- [ ] Documentation matches actual public behavior.
- [ ] Package builds and installs cleanly.
- [ ] Release notes, known limitations and support policy are published.

## 15. Explicitly post-v1.0.0 unless scope changes

- Logging dashboard / web UI
- Built-in admin dashboard
- Built-in full ORM implementation
- Built-in database server or query engine
- Distributed task queue implementation
- Service discovery / microservice platform
- GraphQL engine
- Multi-region orchestration
- Automatic production database migrations
- Unverified NoSQL support

---

## Research references

- ASGI specification and HTTP/WebSocket/lifespan protocols: https://asgi.readthedocs.io/en/stable/specs/index.html
- OWASP API Security Top 10: https://owasp.org/www-project-api-security/
- OWASP Input Validation Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- SQLAlchemy session and transaction management: https://docs.sqlalchemy.org/en/20/orm/session_transaction.html
- Python Packaging User Guide (`pyproject.toml`): https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
