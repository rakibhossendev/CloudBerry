"""Tests for CloudBerry modular architecture, imports, exports, and cycles."""

import pytest

from cloudberry import (
    CircularModuleError,
    CloudBerry,
    Controller,
    DuplicateControllerError,
    DuplicateModuleError,
    MissingDependencyError,
    Module,
    ModuleError,
    Router,
    Service,
    endpoint,
)


def test_module_imports_and_exports_visibility():
    class PublicService(Service):
        def get_value(self):
            return "public"

    class PrivateService(Service):
        def get_secret(self):
            return "private"

    class CoreModule(Module):
        providers = [PublicService, PrivateService]
        exports = [PublicService]

    class FeatureController(Controller):
        def __init__(self, public_service: PublicService):
            self.public_service = public_service

        @endpoint("GET", "/val")
        def val(self, request):
            return {"value": self.public_service.get_value()}

    class FeatureModule(Module):
        imports = [CoreModule]
        controllers = [FeatureController]

    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(FeatureController)
    app.register_modules([FeatureModule])
    app.include_router(router)

    client = app.test_client()
    resp = client.get("/val")
    assert resp.status_code == 200
    assert resp.get_json() == {"value": "public"}


def test_private_provider_not_accessible_to_importing_module():
    class PrivateService(Service):
        pass

    class CoreModule(Module):
        providers = [PrivateService]
        exports = []

    class ConsumerController(Controller):
        def __init__(self, private_service: PrivateService):
            self.private_service = private_service

        @endpoint("GET", "/secret")
        def secret(self, request):
            return {"ok": True}

    class ConsumerModule(Module):
        imports = [CoreModule]
        controllers = [ConsumerController]

    app = CloudBerry(__name__)
    app.register_modules([ConsumerModule])
    with pytest.raises(MissingDependencyError):
        app.bootstrap()


def test_duplicate_module_registration_raises():
    class SampleModule(Module):
        pass

    app = CloudBerry(__name__)
    app.register_module(SampleModule)
    with pytest.raises(DuplicateModuleError):
        app.register_module(SampleModule)


def test_circular_module_dependency_raises():
    class ModA(Module):
        pass

    class ModB(Module):
        imports = [ModA]

    ModA.imports = [ModB]

    app = CloudBerry(__name__)
    with pytest.raises(CircularModuleError):
        app.register_modules([ModA])


def test_invalid_module_and_export_raises():
    class NotAModule:
        pass

    class UnownedService(Service):
        pass

    class BadExportModule(Module):
        exports = [UnownedService]

    app = CloudBerry(__name__)
    with pytest.raises(ModuleError):
        app.register_module(NotAModule)  # type: ignore[arg-type]

    with pytest.raises(ModuleError):
        app.register_module(Module)

    app2 = CloudBerry(__name__)
    app2.register_module(BadExportModule)
    with pytest.raises(ModuleError):
        app2.bootstrap()


def test_duplicate_controller_across_modules_raises():
    class SharedController(Controller):
        @endpoint("GET", "/x")
        def x(self, request):
            return "x"

    class Mod1(Module):
        controllers = [SharedController]

    class Mod2(Module):
        controllers = [SharedController]

    app = CloudBerry(__name__)
    app.register_modules([Mod1, Mod2])
    with pytest.raises(DuplicateControllerError):
        app.bootstrap()


def test_module_lifecycle_hooks():
    events = []

    class LifecycleModule(Module):
        def on_init(self):
            events.append("mod_init")

        def on_destroy(self):
            events.append("mod_destroy")

    app = CloudBerry(__name__)
    app.register_module(LifecycleModule)
    app.bootstrap()
    assert events == ["mod_init"]
    app.shutdown()
    assert events == ["mod_init", "mod_destroy"]
