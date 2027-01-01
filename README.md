# CloudBerry

**CloudBerry v1.0.0** is a modular, object-oriented Python backend framework built on top of **Flask**.

Inspired by NestJS's modular architecture and dependency injection, CloudBerry gives Python developers a clean class-based structure (`Module`, `Controller`, `Service`, `Router`, `Middleware`) while delegating HTTP and WSGI infrastructure to Flask and Werkzeug.

## Installation

```bash
pip install cloudberry
```

## Quick Start

```python
from cloudberry import CloudBerry, Controller, Module, Router, Service, endpoint


class UserService(Service):
    def get_all(self):
        return [{"id": 1, "name": "Rakib"}]


class UserController(Controller):
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    @endpoint("GET", "/")
    def get_users(self, request):
        return self.user_service.get_all()


class UserModule(Module):
    controllers = [UserController]
    providers = [UserService]


app = CloudBerry(__name__)
router = Router(prefix="/users")
router.add_controller(UserController)

app.register_modules([UserModule])
app.include_router(router)

if __name__ == "__main__":
    app.run(port=5000)
```

## Documentation

See [`Docs/README.md`](Docs/README.md) for the full documentation, guides, CRUD example, and production deployment instructions.

## Testing

```bash
pytest -v
```

## License

MIT License — see [`LICENSE`](LICENSE).
