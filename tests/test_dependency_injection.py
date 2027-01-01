"""Tests for Dependency Injection container, scopes, and cycle detection."""

import pytest

from cloudberry import (
    CircularDependencyError,
    CloudBerry,
    Controller,
    MissingDependencyError,
    Module,
    Router,
    Scope,
    Service,
    endpoint,
)
from cloudberry.dependency import DIContainer


def test_constructor_injection_typed_and_untyped():
    class RepoService(Service):
        def items(self):
            return [1, 2, 3]

    class TypedController(Controller):
        def __init__(self, repo_service: RepoService):
            self.repo = repo_service

        @endpoint("GET", "/typed")
        def typed(self, request):
            return {"items": self.repo.items()}

    class UntypedController(Controller):
        def __init__(self, repo_service):
            self.repo = repo_service

        @endpoint("GET", "/untyped")
        def untyped(self, request):
            return {"items": self.repo.items()}

    class AppModule(Module):
        providers = [RepoService]
        controllers = [TypedController, UntypedController]

    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(TypedController)
    router.add_controller(UntypedController)
    app.register_modules([AppModule])
    app.include_router(router)

    client = app.test_client()
    assert client.get("/typed").get_json() == {"items": [1, 2, 3]}
    assert client.get("/untyped").get_json() == {"items": [1, 2, 3]}


def test_singleton_shared_across_modules_and_controllers():
    class CounterService(Service):
        def __init__(self):
            self.count = 0

        def inc(self):
            self.count += 1
            return self.count

    class SharedModule(Module):
        providers = [CounterService]
        exports = [CounterService]

    class CtrlA(Controller):
        def __init__(self, counter: CounterService):
            self.counter = counter

        @endpoint("POST", "/a")
        def a(self, request):
            return {"count": self.counter.inc()}

    class CtrlB(Controller):
        def __init__(self, counter: CounterService):
            self.counter = counter

        @endpoint("GET", "/b")
        def b(self, request):
            return {"count": self.counter.count}

    class ModA(Module):
        imports = [SharedModule]
        controllers = [CtrlA]

    class ModB(Module):
        imports = [SharedModule]
        controllers = [CtrlB]

    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(CtrlA)
    router.add_controller(CtrlB)
    app.register_modules([ModA, ModB])
    app.include_router(router)

    client = app.test_client()
    assert client.post("/a").get_json() == {"count": 1}
    assert client.get("/b").get_json() == {"count": 1}


def test_missing_dependency_raises():
    class UnregisteredService(Service):
        pass

    class BrokenController(Controller):
        def __init__(self, svc: UnregisteredService):
            self.svc = svc

        @endpoint("GET", "/broken")
        def broken(self, request):
            return {}

    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(BrokenController)
    app.include_router(router)

    with pytest.raises(MissingDependencyError):
        app.bootstrap()


def test_circular_dependency_detection():
    class ServiceA(Service):
        pass

    class ServiceB(Service):
        def __init__(self, a: ServiceA):
            self.a = a

    def init_a(self, b: ServiceB):
        self.b = b

    ServiceA.__init__ = init_a  # type: ignore[method-assign]

    container = DIContainer("test")
    container.register(ServiceA)
    container.register(ServiceB)

    with pytest.raises(CircularDependencyError) as exc_info:
        container.resolve(ServiceA)
    assert "ServiceA -> ServiceB -> ServiceA" in str(exc_info.value)


def test_provider_scopes_and_lifecycle():
    events = []

    class SingletonSvc(Service):
        scope = Scope.SINGLETON

        def on_init(self):
            events.append("init_singleton")

        def on_destroy(self):
            events.append("destroy_singleton")

    class TransientSvc(Service):
        scope = Scope.TRANSIENT

    class RequestSvc(Service):
        scope = Scope.REQUEST

    container = DIContainer("scopes")
    container.register(SingletonSvc)
    container.register(TransientSvc)
    container.register(RequestSvc)

    s1 = container.resolve(SingletonSvc)
    s2 = container.resolve(SingletonSvc)
    assert s1 is s2

    t1 = container.resolve(TransientSvc)
    t2 = container.resolve(TransientSvc)
    assert t1 is not t2

    req_cache = {}
    r1 = container.resolve(RequestSvc, request_cache=req_cache)
    r2 = container.resolve(RequestSvc, request_cache=req_cache)
    r3 = container.resolve(RequestSvc, request_cache={})
    assert r1 is r2
    assert r1 is not r3

    container.destroy()
    assert events == ["init_singleton", "destroy_singleton"]
