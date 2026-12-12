# CloudBerry Python

**A modular Python backend framework — target release: v1.0.0**

CloudBerry aims to make backend development clear, flexible, and safe. It is planned as a Python implementation with a separate TypeScript implementation. Both projects will share architectural ideas, but each will use language-appropriate tools.

> **Project status:** Early prototype and active development. This repository is not yet a production-ready v1.0.0 framework. Some APIs in this documentation describe the target design and are marked as planned. Do not assume a feature is available until it is implemented, tested, and listed as supported in the release notes.

## Goals

- A clear application and routing API.
- ASGI-based HTTP handling with sync and async endpoint support.
- Useful Request and Response objects.
- Middleware, validation, dependency injection, and exception handling.
- Integration with established database, server, and security libraries.
- Good tests, documentation, and developer experience.

## Current status

| Area | Status |
|---|---|
| `CloudBerry` application and `endpoint(method, path)` concept | Prototype |
| Basic route registry and exact matching | Prototype |
| Basic Request and Response objects | Draft / prototype |
| ASGI application interface and Uvicorn integration | Planned |
| Dynamic route parameters and route groups | Planned |
| Middleware and exception registry | Planned |
| Validation and dependency injection | Planned |
| SQLAlchemy and Alembic integration | Planned |
| Test client, CLI, WebSockets, plugins | Planned |

The task and feature documents are the source of truth for implementation progress. A feature must have code, automated tests, and documentation before it can be marked implemented.

## Design direction

CloudBerry will use **ASGI** as its production application interface and integrate with a mature ASGI server such as **Uvicorn**. Python's built-in `http.server` is useful for learning and small experiments, but it is not the production server architecture for CloudBerry v1.0.0.

For SQL databases, the initial integration target is **SQLAlchemy 2.x** with **Alembic** for migrations. CloudBerry will not build a new ORM for v1.0.0. Validation should integrate with a maintained library such as Pydantic rather than duplicating a large validation ecosystem.

## Quick start — current prototype

The following is the development prototype API shown in the project discussions. It is useful for learning route registration and request dispatch. It is **not** the final ASGI API and must not be exposed as a production service.

### 1. Create a project

```bash
mkdir cloudberry-demo
cd cloudberry-demo
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Add the package files

Create this structure using the prototype source files from the project repository:

```text
cloudberry-demo/
├── cloudberry/
│   ├── __init__.py
│   ├── app.py
│   ├── routing.py
│   ├── request.py
│   ├── response.py
│   └── server.py
└── example.py
```

The framework source code is not included in this documentation-only pack. Use the matching source revision from the CloudBerry repository. Do not mix prototype files with future ASGI modules.

### 3. Create an application

```python
# example.py
from cloudberry import CloudBerry, Request, Response

app = CloudBerry()


@app.endpoint("GET", "/")
def home(request: Request):
    return Response.html("<h1>Welcome to CloudBerry</h1>")


@app.endpoint("GET", "/hello")
def hello(request: Request):
    name = request.query("name", "Developer")
    return {"message": f"Hello, {name}!"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
```

### 4. Run it

```bash
python example.py
```

Open `http://127.0.0.1:5000/` or `http://127.0.0.1:5000/hello?name=Rakib`.

This quick start assumes the prototype source has been copied into the `cloudberry/` package. It is not an install-from-PyPI instruction; CloudBerry is not represented here as a published package.

## HTTP methods

An endpoint is registered with a method and a path:

```python
@app.endpoint("GET", "/items")
def list_items(request):
    return {"items": []}


@app.endpoint("POST", "/items")
def create_item(request):
    return {"message": "Item created"}
```

Common methods:

- `GET`: read a resource.
- `POST`: create a resource or trigger an operation.
- `PUT`: replace a resource.
- `PATCH`: update part of a resource.
- `DELETE`: remove a resource.
- `HEAD`: request headers without a response body.
- `OPTIONS`: ask which methods or options are supported.

The prototype currently supports a limited method set. Automatic `HEAD` and `OPTIONS` behavior, custom methods, and complete protocol compliance are target features, not guarantees of the prototype.

## Documentation

Start with [`docs/index.md`](docs/index.md). The guides explain the intended API and clearly label planned features. See [`TASK.md`](TASK.md), [`FEATURES_LIST.md`](FEATURES_LIST.md), and [`FOLDER_STRUCTURE.md`](FOLDER_STRUCTURE.md) for implementation planning.

## Development rules

1. Keep the public API small and documented.
2. Keep routing, HTTP, configuration, middleware, and integrations in separate modules.
3. Do not store per-request data in global mutable variables.
4. Use maintained libraries for HTTP serving, cryptography, parsing, and database drivers.
5. Do not block the async event loop with synchronous I/O.
6. Validate untrusted input and apply resource limits.
7. Authentication does not replace authorization checks for each resource.
8. Never log passwords, tokens, session IDs, or secret values.
9. Add tests before marking a feature complete.
10. Document limitations and breaking changes.

## Security notice

The current prototype is for local development and learning. It has not completed a security review and should not be used to handle public production traffic, credentials, or sensitive data.

## License

A license must be selected and added before public distribution. Do not assume this project is open source until a license file is present.