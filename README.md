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
| Modular routers (`Router`, `include_router`, prefixes, duplicate checks) | Prototype |
| Dynamic route parameters (`{param}` segments) | Prototype |
| Route groups (routers included under a prefix) | Prototype |
| Route, prefix and router validation with typed exceptions | Prototype |
| ASGI application interface and Uvicorn integration | Planned |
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

## Dynamic Routing

Dynamic routing allows you to create endpoints with variable URL segments. You can use it when you need to access a specific resource using its ID or another identifier.

### 1. Define a dynamic route

Use curly braces `{}` to define a dynamic parameter in the route path.

```python
@app.endpoint("GET", "/students/{id}")
def get_student(request: Request):
    student_id = request.path_params["id"]

    return {
        "student_id": student_id
    }
```

### 2. Access the route parameter

Use `request.path_params` to access dynamic parameters.

For example, requesting:

```http
GET /students/101
```

Returns:

```json
{
    "student_id": "101"
}
```

**Important:**
- Route parameters are returned as strings.
- Use `int()` when you need an integer value.
- Use dictionary access syntax, such as `request.path_params["id"]`.

### 3. Multiple dynamic parameters

You can define multiple dynamic parameters in one route.

```python
@app.endpoint("GET", "/students/{student_id}/courses/{course_id}")
def get_student_course(request: Request):
    student_id = request.path_params["student_id"]
    course_id = request.path_params["course_id"]

    return {
        "student_id": student_id,
        "course_id": course_id
    }
```

Example request:

```http
GET /students/101/courses/5
```

Response:

```json
{
    "student_id": "101",
    "course_id": "5"
}
```

## Modular Routers

A `Router` is a reusable group of routes. Define endpoints on a router the same way
you define them on the app, then include the router into the app with a prefix.
The prefix is joined with every route path in that router.

### 1. Define a router

```python
from cloudberry import CloudBerry, Router

app = CloudBerry()
router = Router()


@router.endpoint("GET", "/")
def home(request):
    return {"message": "Hello"}


@router.endpoint("POST", "/")
def create_user(request):
    return {"message": "User created"}
```

### 2. Include the router with a prefix

```python
app.include_router(router, prefix="/users")
```

The registered paths become:

| Router path | Prefix | Final path |
|---|---|---|
| `/` | `/users` | `/users` |
| `/` | `/users/` | `/users` (trailing slash is normalized) |
| `/items` | `/api/v1` | `/api/v1/items` |
| `/{id}` | `/users` | `/users/{id}` (dynamic routing still works) |

`prefix=""` and `prefix="/"` are equivalent and leave paths unchanged.

### 3. Include a router directly in app.py

```python
# app.py
from cloudberry import CloudBerry, Router

app = CloudBerry()

router = Router()


@router.endpoint("GET", "/status")
def status(request):
    return {"status": "ok"}


app.include_router(router, prefix="/health")
```

### 4. Include routers through a separate register.py

```python
# register.py
from Test.router.students import router as student_router


def register_routes(app):
    app.include_router(student_router, prefix="/api/v1")
```

```python
# app.py
from cloudberry import CloudBerry
from register import register_routes

app = CloudBerry()
register_routes(app)
```

A runnable version of both styles lives in `Test/app.py` and `Test/register.py`.

### 5. Supported HTTP methods

`Router.endpoint()` accepts the same methods as `app.endpoint()`:
`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`.
Methods are case-insensitive (`"get"` is stored as `GET`).

### 6. Validation and exceptions

Registration never fails silently. Invalid input raises immediately:

| Exception | Raised when |
|---|---|
| `RoutingError` | Unsupported HTTP method, or path/prefix not starting with `/`, or path/prefix containing `?`/`#` |
| `DuplicateRouteError` | The same `method + path` is registered twice (in a router, or already on the app) |
| `InvalidPrefixError` | Prefix is not a string, does not start with `/`, or contains `?`/`#` |
| `InvalidRouterError` | `include_router()` receives something that is not a `Router` |
| `DuplicateRouterError` | The same router object is included more than once (any prefix) |

```python
from cloudberry import DuplicateRouteError, DuplicateRouterError

try:
    app.include_router(router, prefix="/users")
except DuplicateRouteError as error:
    print(error)   # e.g. "Route already registered on app: GET /users"
```

All of these subclass `ValueError` or `TypeError`, so existing
`except ValueError:` / `except TypeError:` code keeps working.

**Rules:**

- Duplicate routes always raise — a route is never silently overwritten.
- A failed `include_router()` call registers **nothing** (all routes are checked
  before any of them are added).
- Including the same router object twice raises `DuplicateRouterError`, even with
  different prefixes.

## Query Parameters

Query parameters allow you to pass additional information through the URL without defining it in the route path.

They are commonly used for searching, filtering, sorting, and pagination.

### 1. Define an endpoint with query parameters

Use `request.query()` to retrieve a query parameter.

```python
@app.endpoint("GET", "/students")
def list_students(request: Request):
    name = request.query("name", "All Students")

    return {
        "name": name
    }
```

### 2. Send query parameters

Example request:

```http
GET /students?name=Rakib
```

Response:

```json
{
    "name": "Rakib"
}
```

The second argument of `request.query()` is the default value. It is returned when the requested parameter does not exist.

For example:

```python
name = request.query("name", "Unknown")
```

If the URL does not contain a `name` parameter, the value will be `"Unknown"`.

### 3. Multiple query parameters

You can retrieve multiple query parameters from the same URL.

```python
@app.endpoint("GET", "/students")
def search_students(request: Request):
    name = request.query("name", "")
    department = request.query("department", "")
    page = int(request.query("page", "1"))

    return {
        "name": name,
        "department": department,
        "page": page
    }
```

Example request:

```http
GET /students?name=Rakib&department=CST&page=2
```

Response:

```json
{
    "name": "Rakib",
    "department": "CST",
    "page": 2
}
```

### Dynamic Routing vs Query Parameters

| Feature | Dynamic Routing | Query Parameters |
|---|---|---|
| Purpose | Identify a specific resource | Filter or customize a request |
| URL example | `/students/101` | `/students?name=Rakib` |
| Access method | `request.path_params["id"]` | `request.query("name")` |
| Defined in | Route path | URL query string |

**Note:** Dynamic routing and query parameters are supported by the current CloudBerry prototype. Query parameter values and route parameters are strings by default, so convert and validate them when necessary.

## Testing

The automated test suite uses the standard library `unittest` (no extra
dependencies). Run it from the repository root:

```bash
python3 -m unittest discover -s tests -t . -v
```

The suite covers route, prefix and router validation, duplicate route and
duplicate router errors, prefix joining, dynamic routes under a prefix, both
router inclusion styles, and regression checks for the original routing
behavior (all HTTP methods, 404/405 responses, `Response.from_result`).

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