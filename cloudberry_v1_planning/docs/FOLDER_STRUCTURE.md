# CloudBerry Python — Proposed Folder Structure

**Target:** v1.0.0  
**Architecture direction:** ASGI-first, modular package, optional integrations.

This is a proposed target structure, not a description of files already implemented. Create folders gradually when their modules are ready; avoid empty modules created only to make the tree look complete.

```text
cloudberry-python/
│
├── src/
│   └── cloudberry/
│       ├── __init__.py
│       ├── application.py
│       ├── types.py
│       ├── constants.py
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py
│       │   ├── lifespan.py
│       │   ├── state.py
│       │   ├── context.py
│       │   └── version.py
│       │
│       ├── http/
│       │   ├── __init__.py
│       │   ├── asgi.py
│       │   ├── request.py
│       │   ├── response.py
│       │   ├── headers.py
│       │   ├── cookies.py
│       │   ├── body.py
│       │   └── status.py
│       │
│       ├── routing/
│       │   ├── __init__.py
│       │   ├── router.py
│       │   ├── registry.py
│       │   ├── matcher.py
│       │   ├── converters.py
│       │   ├── routes.py
│       │   └── url_for.py
│       │
│       ├── middleware/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── manager.py
│       │   ├── cors.py
│       │   ├── trusted_host.py
│       │   ├── security_headers.py
│       │   ├── request_id.py
│       │   ├── rate_limit.py
│       │   └── access_log.py
│       │
│       ├── validation/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── errors.py
│       │   ├── schemas.py
│       │   └── adapters/
│       │       ├── __init__.py
│       │       └── pydantic.py
│       │
│       ├── dependencies/
│       │   ├── __init__.py
│       │   ├── container.py
│       │   ├── resolver.py
│       │   ├── scopes.py
│       │   └── cleanup.py
│       │
│       ├── database/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── config.py
│       │   ├── lifecycle.py
│       │   ├── dependencies.py
│       │   └── sqlalchemy/
│       │       ├── __init__.py
│       │       ├── adapter.py
│       │       ├── sync.py
│       │       ├── async_.py
│       │       ├── sessions.py
│       │       └── transactions.py
│       │
│       ├── security/
│       │   ├── __init__.py
│       │   ├── headers.py
│       │   ├── csrf.py
│       │   ├── cookies.py
│       │   ├── password.py
│       │   ├── authentication.py
│       │   ├── authorization.py
│       │   └── limits.py
│       │
│       ├── exceptions/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── http.py
│       │   ├── handlers.py
│       │   └── responses.py
│       │
│       ├── logging/
│       │   ├── __init__.py
│       │   ├── setup.py
│       │   ├── formatters.py
│       │   ├── filters.py
│       │   ├── redaction.py
│       │   └── access.py
│       │
│       ├── server/
│       │   ├── __init__.py
│       │   ├── runner.py
│       │   └── uvicorn.py
│       │
│       ├── background/
│       │   ├── __init__.py
│       │   └── tasks.py
│       │
│       ├── files/
│       │   ├── __init__.py
│       │   ├── uploads.py
│       │   └── downloads.py
│       │
│       ├── websocket/
│       │   ├── __init__.py
│       │   └── connection.py
│       │
│       ├── plugins/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   └── manager.py
│       │
│       ├── cli/
│       │   ├── __init__.py
│       │   └── commands.py
│       │
│       └── testing/
│           ├── __init__.py
│           ├── client.py
│           ├── fixtures.py
│           └── overrides.py
│
├── tests/
│   ├── unit/
│   │   ├── test_application.py
│   │   ├── test_routing.py
│   │   ├── test_request.py
│   │   ├── test_response.py
│   │   ├── test_validation.py
│   │   ├── test_middleware.py
│   │   ├── test_dependencies.py
│   │   └── test_logging.py
│   │
│   ├── integration/
│   │   ├── test_asgi_server.py
│   │   ├── test_database.py
│   │   ├── test_transactions.py
│   │   ├── test_auth.py
│   │   └── test_uploads.py
│   │
│   ├── security/
│   │   ├── test_input_limits.py
│   │   ├── test_mass_assignment.py
│   │   ├── test_log_redaction.py
│   │   ├── test_headers.py
│   │   └── test_authz_boundaries.py
│   │
│   └── conftest.py
│
├── examples/
│   ├── hello_world/
│   ├── json_api/
│   ├── validation/
│   ├── middleware/
│   ├── database/
│   ├── authentication/
│   └── async_api/
│
├── docs/
│   ├── index.md
│   ├── getting_started/
│   ├── concepts/
│   ├── guides/
│   ├── security/
│   ├── integrations/
│   ├── deployment/
│   └── reference/
│
├── benchmarks/
├── scripts/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── security.yml
│       └── release.yml
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── TASK.md
├── FEATURES_LIST.md
├── FOLDER_STRUCTURE.md
├── DOCUMENTATION.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## Module responsibilities

| Module | Responsibility |
|---|---|
| `application.py` | Public `CloudBerry` app object and registration API |
| `core/` | Configuration, app state and lifecycle |
| `http/` | ASGI request/response abstractions and HTTP primitives |
| `routing/` | Route declaration, matching, conversion and URL generation |
| `middleware/` | Middleware contract, ordering and built-ins |
| `validation/` | Validation contract and external schema adapters |
| `dependencies/` | Dependency resolution and scoped cleanup |
| `database/` | Database lifecycle and SQLAlchemy integration |
| `security/` | Security helpers and integrations; no custom cryptography |
| `exceptions/` | Framework exceptions and safe error responses |
| `logging/` | Formatting, request logs, redaction and filters |
| `server/` | ASGI server integration and CLI runner |
| `background/` | In-process background task interface |
| `files/` | Safe upload/download handling |
| `websocket/` | ASGI WebSocket abstractions |
| `plugins/` | Extension lifecycle and compatibility |
| `cli/` | Developer commands |
| `testing/` | Test client and dependency overrides |

## Architecture rules

1. `application.py` is the public composition layer; it should not contain the entire HTTP implementation.
2. `routing/` must not own database sessions or authentication state.
3. `http/` must not import optional ORM or validation packages.
4. Optional integrations belong behind adapters and optional dependencies.
5. Do not keep per-request state in module-level mutable globals.
6. Every resource with a lifecycle must have deterministic cleanup.
7. Keep sync and async paths explicit; do not call blocking database or filesystem work on the event loop.
8. Public imports should be deliberate and documented.
9. Avoid circular imports; use protocols/types in shared modules where needed.
10. The folder tree is a target, not a mandate to implement every module before the first test passes.
