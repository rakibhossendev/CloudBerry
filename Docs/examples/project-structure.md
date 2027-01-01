# Production-Ready Project Structure

For real-world applications, organize your CloudBerry project by **feature module** rather than grouping all controllers in one folder and all services in another.

## Recommended Folder Layout

```text
my_app/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Application factory: create_app()
│   ├── app_module.py            # Root AppModule importing feature modules
│   ├── routes.py                # Root Router composing feature routers under /api/v1
│   │
│   ├── core/                    # App-wide config, shared services, custom exceptions
│   │   ├── __init__.py
│   │   ├── config.py            # Reads environment variables into CloudBerryConfig
│   │   ├── shared_module.py     # SharedModule exporting cross-cutting services
│   │   └── exceptions.py        # Domain-specific HttpException subclasses
│   │
│   ├── middleware/              # Custom Request/Response middleware
│   │   ├── __init__.py
│   │   └── request_id.py
│   │
│   ├── modules/                 # Feature modules (MVC + DI per feature)
│   │   ├── __init__.py
│   │   ├── users/
│   │   │   ├── __init__.py
│   │   │   ├── model.py         # User(Model)
│   │   │   ├── service.py       # UserService(Service)
│   │   │   ├── controller.py    # UserController(Controller)
│   │   │   ├── router.py        # users_router = Router(prefix="/users")
│   │   │   └── module.py        # UserModule(Module)
│   │   │
│   │   └── orders/
│   │       ├── __init__.py
│   │       ├── model.py         # Order(Model)
│   │       ├── service.py       # OrderService(Service)
│   │       ├── controller.py    # OrderController(Controller)
│   │       ├── router.py        # orders_router = Router(prefix="/orders")
│   │       └── module.py        # OrderModule(Module)
│   │
│   ├── templates/               # Jinja2 HTML views (for MVC web pages)
│   │   ├── base.html
│   │   └── users/
│   │       └── list.html
│   │
│   └── static/                  # CSS, JS, images
│       └── styles.css
│
├── tests/                       # pytest suite using app.test_client()
│   ├── conftest.py
│   ├── test_users.py
│   └── test_orders.py
│
├── wsgi.py                      # Production WSGI entrypoint (Gunicorn / Waitress)
├── pyproject.toml               # Dependencies and tool configuration
└── .env.example                 # Environment variable template (never commit .env)
```

## Key Files Explained

### 1. Feature Module (`app/modules/users/module.py`)

```python
from cloudberry import Module
from .controller import UserController
from .service import UserService


class UserModule(Module):
    controllers = [UserController]
    providers = [UserService]
    exports = [UserService]
```

### 2. Feature Router (`app/modules/users/router.py`)

```python
from cloudberry import Router
from .controller import UserController

users_router = Router(prefix="/users")
users_router.add_controller(UserController)
```

### 3. Root Router (`app/routes.py`)

```python
from cloudberry import Router
from app.modules.users.router import users_router
from app.modules.orders.router import orders_router


def build_root_router() -> Router:
    api_router = Router(prefix="/api/v1")
    api_router.include_router(users_router)
    api_router.include_router(orders_router)
    return api_router
```

### 4. Application Factory (`app/main.py`)

```python
import os
from cloudberry import CloudBerry
from app.app_module import AppModule
from app.routes import build_root_router
from app.middleware.request_id import RequestIdMiddleware


def create_app() -> CloudBerry:
    debug = os.getenv("CLOUDBERRY_DEBUG", "false").lower() == "true"
    app = CloudBerry(
        __name__,
        config={
            "env": "development" if debug else "production",
            "debug": debug,
            "secret_key": os.getenv("SECRET_KEY"),
        },
        template_folder="templates",
        static_folder="static",
    )
    app.add_middleware(RequestIdMiddleware)
    app.register_modules([AppModule])
    app.include_router(build_root_router())
    return app
```

### 5. Production Entrypoint (`wsgi.py`)

```python
from app.main import create_app

app = create_app()
```

Run in production with Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```
