# Modular System

Modules organize an application into cohesive feature blocks. Every `Module` subclass declares up to four class attributes:

```python
from cloudberry import Module


class UserModule(Module):
    imports = []
    controllers = []
    providers = []
    exports = []
```

## Provider Visibility Rules

1. **Private by default:** A provider listed in `providers` is only visible inside that module.
2. **Explicit exports:** To share a provider with other modules, include it in `exports`.
3. **Importing modules:** When `OrderModule` lists `UserModule` in `imports`, `OrderModule` can inject providers from `UserModule.exports` — not private providers from `UserModule.providers`.
4. **Shared singletons:** Imported singleton providers share the exact same instance as the exporting module.

## Validation

- **Duplicate module:** Registering the same module class twice raises `DuplicateModuleError`.
- **Circular imports:** If `ModuleA` imports `ModuleB` and `ModuleB` imports `ModuleA`, CloudBerry raises `CircularModuleError`.
- **Invalid export:** Exporting a provider that is neither in `providers` nor re-exported from `imports` raises `ModuleError`.
- **Duplicate controller:** Declaring the same controller in two different modules raises `DuplicateControllerError`.
