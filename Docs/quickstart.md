# Quick Start

This guide shows how to build a small CloudBerry application with a `Service`, a `Controller`, a `Module`, and a `Router`.

## Create `app.py`

```python
from cloudberry import CloudBerry, Controller, Module, Router, Service, endpoint


class GreetingService(Service):
    def get_greeting(self, name: str) -> str:
        return f"Hello, {name}!"


class GreetingController(Controller):
    def __init__(self, greeting_service: GreetingService):
        self.greeting_service = greeting_service

    @endpoint("GET", "/")
    def hello(self, request):
        name = request.query("name", "World")
        return {"message": self.greeting_service.get_greeting(name)}


class GreetingModule(Module):
    controllers = [GreetingController]
    providers = [GreetingService]


app = CloudBerry(__name__, debug=True)

router = Router(prefix="/greet")
router.add_controller(GreetingController)

app.register_modules([GreetingModule])
app.include_router(router)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
```

## Run the Application

```bash
python app.py
```

Test it in your browser or with `curl`:

```bash
curl "http://127.0.0.1:5000/greet?name=Rakib"
```

Response:

```json
{"message": "Hello, Rakib!"}
```

## Common Mistakes

- **Forgetting `app.register_modules([GreetingModule])`:** If `GreetingController` depends on `GreetingService`, CloudBerry needs the module registered so it knows where `GreetingService` comes from.
- **Using `app.run()` in production:** `app.run()` uses Flask's built-in development server. Use a production WSGI server like Gunicorn in production.
