"""Tests for CloudBerry application initialization, configuration, and lifecycle."""

import pytest

from cloudberry import CloudBerry, CloudBerryConfig, ConfigurationError, Controller, Router, endpoint


class HealthController(Controller):
    @endpoint("GET", "/health")
    def health(self, request):
        return {"status": "ok"}


def test_app_initialization_defaults():
    app = CloudBerry(__name__)
    assert app.config.env == "production"
    assert app.config.debug is False
    assert app.config.testing is False
    assert app.config.max_content_length == 1_048_576


def test_app_initialization_with_debug_and_dict_config():
    app = CloudBerry(
        __name__,
        config={"secret_key": "dev-secret", "max_content_length": 2048},
        debug=True,
    )
    assert app.config.debug is True
    assert app.config.env == "development"
    assert app.config.secret_key == "dev-secret"
    assert app.config.max_content_length == 2048


@pytest.mark.parametrize(
    "bad_config",
    [
        {"env": "staging"},
        {"debug": "yes"},
        {"testing": 1},
        {"secret_key": 12345},
        {"max_content_length": 0},
        {"max_content_length": -10},
        {"max_content_length": True},
        {"json_sort_keys": "no"},
        "not-a-dict",
    ],
)
def test_invalid_configuration_raises(bad_config):
    with pytest.raises(ConfigurationError):
        CloudBerry(__name__, config=bad_config)


def test_lifecycle_startup_and_shutdown_hooks():
    events = []
    app = CloudBerry(__name__)
    app.on_startup(lambda: events.append("start_1"))
    app.on_startup(lambda: events.append("start_2"))
    app.on_shutdown(lambda: events.append("stop_1"))
    app.on_shutdown(lambda: events.append("stop_2"))

    app.bootstrap()
    # Second bootstrap is idempotent
    app.bootstrap()
    assert events == ["start_1", "start_2"]

    app.shutdown()
    # Shutdown runs in reverse order; second shutdown is a no-op
    app.shutdown()
    assert events == ["start_1", "start_2", "stop_2", "stop_1"]


def test_invalid_lifecycle_hook_raises():
    app = CloudBerry(__name__)
    with pytest.raises(TypeError):
        app.on_startup("not-callable")
    with pytest.raises(TypeError):
        app.on_shutdown(123)


def test_wsgi_callable_interface():
    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(HealthController)
    app.include_router(router)

    captured = {}

    def start_response(status, headers):
        captured["status"] = status
        captured["headers"] = dict(headers)

    environ = {
        "REQUEST_METHOD": "GET",
        "PATH_INFO": "/health",
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "80",
        "wsgi.url_scheme": "http",
        "wsgi.input": b"",
    }
    body = b"".join(app(environ, start_response))
    assert captured["status"].startswith("200")
    assert b'"status"' in body
