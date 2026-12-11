# CloudBerry Python — Features List

**Target:** v1.0.0  
**Status policy:** A feature is `Implemented` only after code, tests and documentation exist.  
**Current project state:** Early prototype; no production feature has been verified in the available conversation.

## Status summary

| Status | Meaning |
|---|---|
| Prototype | Draft code/design exists; not complete or verified |
| Planned | Required for v1.0.0; not implemented |
| Post-v1.0 | Deliberately deferred |
| Release blocker | Must pass before stable release |

## A. Currently present in the conversation prototype

| Feature | Status | Notes |
|---|---|---|
| `CloudBerry` class skeleton | Prototype | Basic class idea only |
| `endpoint(method, route)` API | Prototype | Decorator registration draft; not verified |
| Route dictionary keyed by method/path | Prototype | Proposed design |
| Basic GET response | Prototype | Hard-coded `BaseHTTPRequestHandler` response |
| Basic HTTP server startup | Prototype | `HTTPServer` draft; not production-ready |
| Request dispatch | Prototype | Incomplete in user's draft; a later example was proposed |
| 404 / 405 | Prototype | Suggested, not verified |

**Nothing in this table should be represented as production-ready.**

## B. v1.0.0 required feature set

### 1. Application and lifecycle

- Application instance and isolated state
- Typed configuration
- Development / testing / production environments
- ASGI application interface
- Startup and shutdown lifespan hooks
- Graceful shutdown
- Multiple independent app instances
- Version and compatibility metadata

### 2. HTTP and server

- ASGI HTTP protocol support
- Uvicorn integration
- Sync and async endpoints
- Safe sync-to-threadpool execution
- Request disconnect and cancellation handling
- Configurable body/header limits
- HTTP status and header correctness
- Production deployment documentation

### 3. Routing

- `@app.endpoint("GET", "/")`
- GET, POST, PUT, PATCH, DELETE, OPTIONS, HEAD
- Custom method validation
- Exact and dynamic route matching
- Path and query parameters
- Route names and URL generation
- Route groups and prefixes
- Duplicate route detection
- 404 and 405 handling
- Correct `Allow` header
- Route-level middleware and dependencies

### 4. Request

- Method, URL, path and query parameters
- Path parameters
- Headers and cookies
- JSON body parsing
- URL-encoded form parsing
- Multipart form and file upload parsing
- Request ID and safe client metadata
- Configurable size limits
- Malformed request handling

### 5. Response

- JSON, HTML, text and bytes
- Custom status codes and headers
- Cookies with secure attributes
- Redirects
- File and streaming responses
- Safe serialization
- Correct content types and response lifecycle

### 6. Validation and serialization

- Request body validation
- Query, path, header and form validation
- Schema-based validation
- Nested models and collections
- Custom validators
- Consistent 422 error format
- Field allowlists / mass-assignment protection
- Input size, depth and length limits
- Pydantic v2 integration adapter (recommended)

Validation is not authorization. A valid `user_id` does not prove the requester may access that user's record.

### 7. Middleware

- Global middleware
- Router and route-level middleware
- Sync and async middleware
- Deterministic execution order
- Request context and request ID
- Exception-aware middleware
- CORS with explicit origins
- Trusted host validation
- Security headers
- Request size limits
- Rate limiting integration
- Access logging

### 8. Database and ORM

**v1.0.0 recommendation:** SQLAlchemy 2.x integration as the supported SQL database layer. CloudBerry should not create a new ORM engine from scratch.

- SQLAlchemy Core integration
- SQLAlchemy ORM integration
- Sync and async engine/session support
- PostgreSQL, MySQL and SQLite through maintained SQLAlchemy dialects/drivers
- Connection pool configuration
- Request-scoped session dependency
- Transaction context
- Commit / rollback behavior
- Guaranteed session cleanup
- Parameterized query examples and safe query patterns
- Database URL and credential redaction
- Alembic migration integration
- Health/readiness checks
- Integration tests for rollback, cleanup and concurrent requests

NoSQL adapters should be separately scoped and tested. Do not claim that every database is supported merely because a generic adapter interface exists.

### 9. Security

Security is mandatory across all modules:

- Secure defaults and production debug-off
- Server-side input validation
- Explicit writable-field allowlists
- Authentication and authorization extension points
- Object-level authorization guidance
- CSRF protection for cookie-based browser authentication
- Secure cookie attributes
- CORS allowlists
- Trusted proxy configuration
- Host validation
- Request and upload limits
- Rate limiting
- Safe error responses
- Safe file handling
- Parameterized database access
- Secret redaction in logs and exceptions
- Dependency vulnerability scanning
- Security regression tests

### 10. Authentication and authorization

- Authentication provider interface
- Session integration
- Bearer-token integration
- JWT integration through established libraries
- Password hashing integration using established algorithms/libraries
- Route-level access dependencies
- Role and permission primitives
- CSRF support for cookie sessions
- Expiration, revocation and invalid-token handling
- Object-level authorization documentation

CloudBerry must not promise that authentication alone protects database objects. Application developers still need authorization checks for each resource and operation.

### 11. Logging and observability

**v1.0.0 logging goal:** polished terminal logs and structured production logs; dashboard UI is post-v1.0.

- Central logging configuration
- Readable development console formatter
- Optional colors in development
- Structured JSON production logs
- DEBUG / INFO / WARNING / ERROR / CRITICAL
- Timestamp and severity
- Request ID / correlation ID
- Method, route template, status and duration
- Exception logs
- Security event logs
- Secret and PII redaction
- Log injection protection
- No request body logging by default
- Health and readiness helpers
- Metrics/tracing integration hooks

### 12. Dependency injection

- Dependency provider registration
- Function parameter injection
- Request-scoped dependencies
- Singleton and transient lifetimes
- Async dependency providers
- Cleanup/finalizer support
- Dependency overrides for tests
- Circular dependency detection

### 13. Background work and files

- Background task interface
- Async background tasks
- Clear failure semantics
- Secure file upload
- File size and content checks
- Generated storage filenames
- Safe file download and streaming

In-process background tasks are not durable. Persistent jobs require an external queue integration.

### 14. WebSockets

- ASGI WebSocket support
- Accept, receive, send and close
- Disconnect handling
- Authentication integration
- Connection lifecycle tests

### 15. Testing

- Test client
- ASGI request simulation
- Sync and async tests
- Dependency overrides
- Middleware tests
- Database integration tests
- Exception tests
- Security regression tests

### 16. CLI and developer experience

- `cloudberry --version`
- `cloudberry dev`
- `cloudberry run`
- `cloudberry routes`
- `cloudberry check`
- Development reload
- Type hints and IDE autocomplete
- Consistent errors
- Project scaffolding (if time allows)

### 17. API documentation and packaging

- OpenAPI generation
- Interactive API docs integration
- `pyproject.toml`
- Build wheel and source distribution
- PyPI publishing workflow
- CI/CD
- Supported Python matrix
- Linting and type checking
- Changelog and release notes
- Security reporting policy

## C. Post-v1.0.0

- Logging dashboard / UI
- Built-in full ORM
- Built-in admin panel
- GraphQL engine
- Distributed task queue
- Service discovery
- Multi-region deployment management
- Built-in microservice orchestration
- Unverified database adapters

## D. Security acceptance principles

1. Fail closed when a security control cannot make a safe decision.
2. Validate all untrusted input on the server.
3. Use parameterized database queries; never build SQL by concatenating user input.
4. Keep authentication, authorization and validation separate.
5. Apply resource limits to body size, uploads, collections, timeouts and rate.
6. Never expose tracebacks, credentials or internal connection details in client responses.
7. Never log passwords, access tokens, session IDs, authorization headers or sensitive request bodies.
8. Test security behavior, not just happy paths.
9. Use maintained dependencies for cryptography, parsing, database drivers and protocol serving.
10. Do not describe the framework as secure until its threat model, tests and review are complete.
