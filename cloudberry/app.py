import logging
from .routing import Router
from .server import CloudBerryServer


class CloudBerry:
    def __init__(self, max_body_size: int = 1_048_576):
        if max_body_size <= 0:
            raise ValueError("max_body_size must be greater than zero")

        self.router = Router()
        self.max_body_size = max_body_size
        self.logger = logging.getLogger("cloudberry")

    def endpoint(self, method: str, route: str):
        def decorator(handler):
            self.router.add_route(method, route, handler)
            return handler

        return decorator

    def run(self, host: str = "127.0.0.1", port: int = 8000):
        server = CloudBerryServer(
            self,
            host=host,
            port=port
        )

        server.start()
