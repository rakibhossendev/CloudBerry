# Modular Architecture

CloudBerry is designed around **feature modules**. Instead of putting all routes, services, and models into a single file, you split your application into self-contained modules that communicate through explicit boundaries.

## What Is a Module?

A `Module` subclass groups everything needed for one business capability (such as `Users`, `Orders`, or `Billing`):

```python
from cloudberry import Module


class UserModule(Module):
    imports = []       # Other modules whose exported services this module needs
    controllers = []   # Controller classes owned by this module
    providers = []     # Service/provider classes created by this module
    exports = []       # Subset of providers shared with importing modules
```

## Provider Visibility Rules

CloudBerry enforces strict encapsulation between modules:

1. **Private by default:** A service listed in `providers` is only visible to controllers and services inside that same module.
2. **Explicit exports:** To let other modules inject a service, add it to `exports`.
3. **Importing modules:** When `OrderModule` lists `UserModule` in `imports`, `OrderModule` can inject services from `UserModule.exports` — never private services from `UserModule.providers`.
4. **Shared singletons:** When a singleton service is exported by `UserModule` and imported by `OrderModule`, both modules receive the **exact same instance**.
5. **Re-exporting:** A module can re-export a provider it imported from another module by including it in its own `exports`.

## Step-by-Step: How to Handle a Modular System

### Step 1: Build a Shared Core Module (Optional)

Put cross-cutting services (such as logging, email, or configuration helpers) in a shared module and export them:

```python
from cloudberry import Module, Service


class MailService(Service):
    def send(self, to: str, subject: str) -> None:
        print(f"Sending '{subject}' to {to}")


class SharedModule(Module):
    providers = [MailService]
    exports = [MailService]
```

### Step 2: Build Feature Modules

Each feature module imports only what it needs and exports only its public service interface:

```python
from cloudberry import Controller, Module, Service, endpoint


class UserService(Service):
    def __init__(self, mail_service: MailService):
        self.mail_service = mail_service
        self.users = []

    def create(self, name: str, email: str) -> dict:
        user = {"id": len(self.users) + 1, "name": name, "email": email}
        self.users.append(user)
        self.mail_service.send(email, "Welcome!")
        return user


class UserController(Controller):
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    @endpoint("POST", "/")
    def create_user(self, request):
        data = request.json
        return self.user_service.create(data["name"], data["email"]), 201


class UserModule(Module):
    imports = [SharedModule]
    controllers = [UserController]
    providers = [UserService]
    exports = [UserService]  # Other modules can inject UserService, not MailService directly
```

### Step 3: Compose a Root `AppModule`

Registering `AppModule` automatically discovers all modules in `imports` in topological order:

```python
class AppModule(Module):
    imports = [SharedModule, UserModule]
```

### Step 4: Wire Routers Separately from Modules

Modules manage **dependency injection and ownership**; `Router` manages **URL prefixes**:

```python
from cloudberry import CloudBerry, Router

app = CloudBerry(__name__)

api_router = Router(prefix="/api/v1")
users_router = Router(prefix="/users")
users_router.add_controller(UserController)
api_router.include_router(users_router)

app.register_modules([AppModule])
app.include_router(api_router)
```

## Validation & Common Mistakes

| Mistake | Exception Raised | How to Fix |
|---|---|---|
| Two modules import each other (`A -> B -> A`) | `CircularModuleError` | Extract shared logic into a third `SharedModule` imported by both. |
| Using a non-exported service from another module | `MissingDependencyError` | Add the service to `exports` in the owning module. |
| Exporting a service not in `providers` or `imports` | `ModuleError` | Add the service to `providers` first. |
| Putting the same `Controller` in two modules | `DuplicateControllerError` | Each controller must belong to exactly one module. |
| Registering the same module twice explicitly | `DuplicateModuleError` | Register each top-level module once (or use `AppModule`). |
