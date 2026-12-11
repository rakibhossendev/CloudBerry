from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

class RequestHandler(BaseHTTPRequestHandler):
    app = None

    def dispatch(self):
        method = self.command
        route = urlsplit(self.path).path
        handler = self.app.routes.get((method, route))
        if handler is None:
            allowed_methods = [
                registered_method
                for registered_method, registered_route in self.app.routes
                if registered_route == route
            ]

            if allowed_methods:
                self.send_response(405)
                self.send_header("Allow", ", ".join(allowed_methods))
                self.end_headers()
                self.wfile.write(b"405 Method Not Allowed")
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"404 Route Not Found")

            return

        response = handler()

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

        if isinstance(response, bytes):
            self.wfile.write(response)
        else:
            self.wfile.write(str(response).encode("utf-8"))

    def do_GET(self):
        self.dispatch()

    def do_POST(self):
        self.dispatch()

    def do_PUT(self):
        self.dispatch()

    def do_PATCH(self):
        self.dispatch()

    def do_DELETE(self):
        self.dispatch()


class CloudBerry:
    def __init__(self):
        self.routes = {}

    def endpoint(self, method: str, route: str):
        def decorator(handler):
            key = (method.upper(), route)
            if key in self.routes:
                raise ValueError(f"Route already registered: {key}")

            self.routes[key] = handler

            return handler

        return decorator

    def start_server(self, port: int = 8000):
        RequestHandler.app = self
        server = HTTPServer(
            ("localhost", port),
            RequestHandler
        )

        print("---------------------------------")
        print("       WELCOME CLOUD BERRY       ")
        print("---------------------------------")
        print(f"CloudBerry running on http://localhost:{port}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nCloudBerry server stopped.")
        finally:
            server.server_close()
