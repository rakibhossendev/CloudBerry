# CloudBerry Python — Documentation Plan

**Target release:** v1.0.0  
**Audience:** Python backend developers  
**Documentation goal:** Accurate, secure, runnable guidance for every stable public API.

## 1. Documentation principles

- Every documented feature must exist and have tests.
- Every code example must run from a clean environment.
- Clearly label sync and async examples.
- Explain defaults, configuration and failure behavior.
- Security-sensitive examples must use safe defaults.
- Never include real credentials or production secrets.
- Document limitations; do not claim universal database or server compatibility.
- Keep Python and TypeScript framework concepts consistent where appropriate, but document language-specific behavior honestly.

## 2. Proposed documentation site structure

```text
docs/
├── index.md
├── getting_started/
│   ├── installation.md
│   ├── first_application.md
│   ├── project_layout.md
│   └── development_server.md
├── concepts/
│   ├── application_lifecycle.md
│   ├── asgi.md
│   ├── sync_and_async.md
│   ├── routing.md
│   ├── request_response.md
│   ├── middleware.md
│   ├── dependency_injection.md
│   └── error_handling.md
├── guides/
│   ├── validation.md
│   ├── database_sqlalchemy.md
│   ├── transactions.md
│   ├── migrations_alembic.md
│   ├── authentication.md
│   ├── authorization.md
│   ├── file_uploads.md
│   ├── background_tasks.md
│   ├── websockets.md
│   ├── logging.md
│   ├── configuration.md
│   └── testing.md
├── security/
│   ├── security_overview.md
│   ├── secure_defaults.md
│   ├── cors_csrf_cookies.md
│   ├── database_security.md
│   ├── upload_security.md
│   ├── logging_redaction.md
│   └── production_checklist.md
├── integrations/
│   ├── sqlalchemy.md
│   ├── pydantic.md
│   ├── uvicorn.md
│   └── observability.md
├── deployment/
│   ├── production.md
│   ├── reverse_proxy.md
│   ├── environment.md
│   └── health_checks.md
└── reference/
    ├── application_api.md
    ├── routing_api.md
    ├── request_api.md
    ├── response_api.md
    ├── middleware_api.md
    ├── configuration_api.md
    ├── exceptions_api.md
    └── cli.md
```

## 3. Getting started

### Installation

Document:
- Supported Python versions
- Virtual environment setup
- Core installation
- Optional extras for server, validation and database integrations
- How to verify installation
- How to upgrade safely

Do not publish install commands for extras until their dependency names are fixed in `pyproject.toml`.

### First application

Target public API (illustrative until implemented):

```python
from cloudberry import CloudBerry

app = CloudBerry()


@app.endpoint("GET", "/")
def home():
    return {"message": "Welcome to CloudBerry"}


if __name__ == "__main__":
    app.run()
```

Document the difference between the development runner and production ASGI deployment. Do not imply the built-in development server is suitable for public production traffic.

## 4. Core concepts

### Application lifecycle

Explain:
- Creating an application instance
- App state and configuration
- Startup and shutdown hooks
- Lifespan failure behavior
- Multiple app instances and isolation

### Routing

Document the stable API:

```python
@app.endpoint("GET", "/")
def home():
    return {"message": "Home"}


@app.endpoint("POST", "/users")
def create_user(request):
    ...
```

Explain:
- Supported methods
- Path parameters
- Query parameters
- Route groups and prefixes
- Duplicate route errors
- 404 vs 405
- Route names and URL generation

### Request and response

Document:
- Request body parsing
- JSON and form data
- Headers and cookies
- Body limits
- Response types
- Status codes
- Streaming and file responses
- Error behavior for malformed or unsupported content

### Middleware

Explain:
- Middleware interface
- Global vs route-level scope
- Execution order
- Sync and async behavior
- Short-circuit responses
- Exception and cancellation behavior
- Built-in middleware configuration

## 5. Validation

Provide examples for:
- JSON body schema
- Query parameter validation
- Path parameter validation
- Nested objects and lists
- Custom validators
- Validation error response shape
- Size and complexity limits

Clearly explain that validation does not replace authorization, output encoding or parameterized database queries.

## 6. Database and ORM guide

**Supported v1.0.0 path:** SQLAlchemy 2.x integration.

Document:
- Supported SQL dialects and required drivers
- Database URL configuration
- Secret management
- Sync vs async engine
- Connection pool configuration
- Request-scoped session
- Transaction boundaries
- Commit / rollback semantics
- Session cleanup
- Alembic migrations
- Testing with temporary/test databases
- Safe parameterized queries
- Least-privilege database users
- Avoiding N+1 queries and unbounded result sets

Illustrative API only:

```python
@app.endpoint("GET", "/users")
def list_users(db = Depends(get_session)):
    return db.execute(...)
```

The actual public dependency and response API must be settled before publishing a runnable example.

Never recommend interpolating untrusted input into SQL strings. Use SQLAlchemy expressions or bound parameters.

## 7. Security guide

Include:
- Threat model and security responsibilities
- Secure production configuration
- Authentication vs authorization
- Object-level authorization
- CORS and CSRF
- Cookie security
- Trusted proxy settings
- Host validation
- Request and upload limits
- Safe error responses
- Database security
- Dependency updates
- Security reporting process

Include an OWASP API Security Top 10 mapping. Emphasize broken object-level authorization, broken authentication, property-level authorization, resource consumption, security misconfiguration and unsafe upstream API consumption.

## 8. Logging guide

Document:
- Development console format
- Production JSON format
- Log levels
- Request ID correlation
- Method, route template, status and duration
- Exception logging
- Redaction behavior
- How to configure output destinations
- Why request bodies and secrets are not logged by default

Example output (illustrative):

```text
2026-12-12 10:20:30 INFO  request.completed
request_id=... method=GET route=/users status=200 duration_ms=12
```

The future logging UI/dashboard is not part of v1.0.0.

## 9. Testing guide

Document:
- Test client setup
- Sync and async test examples
- Dependency overrides
- Middleware tests
- Database isolation
- Transaction rollback tests
- Authentication/authorization tests
- Security regression tests
- Running the full test suite

## 10. Deployment guide

Document:
- ASGI server deployment
- Uvicorn configuration
- Reverse proxy and trusted proxy settings
- TLS termination assumptions
- Environment variables and secrets
- Worker and concurrency configuration
- Timeouts and body limits
- Health/readiness checks
- Graceful shutdown
- Logging and monitoring
- Production security checklist

## 11. CLI reference

Document every command, arguments, exit codes and environment behavior:

- `cloudberry --version`
- `cloudberry dev`
- `cloudberry run`
- `cloudberry routes`
- `cloudberry check`

Only document commands that actually ship.

## 12. API reference requirements

For each public class/function document:
- Purpose
- Signature and types
- Parameters
- Return value
- Exceptions
- Sync/async behavior
- Lifecycle and cleanup
- Security notes
- Runnable example
- Stability status

## 13. Release documentation

Before v1.0.0 publish:
- Installation guide
- Quick start
- Routing and HTTP reference
- Validation guide
- Middleware guide
- Database integration guide
- Security guide
- Logging guide
- Testing guide
- Deployment guide
- API reference
- Changelog and migration policy
- Known limitations

## 14. Research references

- ASGI specifications: https://asgi.readthedocs.io/en/stable/specs/index.html
- ASGI lifespan: https://asgi.readthedocs.io/en/stable/specs/lifespan.html
- OWASP API Security Top 10: https://api-security.owasp.org/
- OWASP Input Validation Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- SQLAlchemy ORM session basics: https://docs.sqlalchemy.org/en/20/orm/session_basics.html
- SQLAlchemy transactions: https://docs.sqlalchemy.org/en/20/orm/session_transaction.html
- Python Packaging User Guide: https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
