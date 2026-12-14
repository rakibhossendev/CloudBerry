from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import logging
from .request import Request
from .response import Response

logger = logging.getLogger("cloudberry.server")

class CloudBerryServer:
    def __init__(self, app, host, port):
        self.app = app
        self.host = host
        self.port = port
        self._server = None

    def _create_handler_class(self):
        router = self.app.router
        max_body_size = self.app.max_body_size

        class Handler(BaseHTTPRequestHandler):
            server_version = "CloudBerry"
            sys_version = ""

            def _dispatch(self):

                # 1. Read Content-Length
                try:
                    content_length = int(self.headers.get("Content-Length", "0"))

                except ValueError:
                    self._send_response(
                        Response.json(
                            {"error": "Invalid Content-Length"},
                            400
                        )
                    )
                    return

                # 2. Validate request body size
                if content_length < 0 or content_length > max_body_size:
                    self._send_response(
                        Response.json(
                            {"error": "Request body too large"},
                            413
                        )
                    )
                    return

                # 3. Read request body
                body = (
                    self.rfile.read(content_length)
                    if content_length
                    else b""
                )

                # 4. Create Request object
                request = Request(
                    method=self.command,
                    target=self.path,
                    headers=self.headers,
                    body=body
                )

                # 5. Resolve route
                handler, route_data = router.resolve(
                    request.method,
                    request.path
                )

                # 6. Handle 404 and 405
                if handler is None:
                    if route_data:
                        response = Response.json(
                            {"error": "Method not allowed"},
                            405
                        )
                        response.headers["Allow"] = ", ".join(route_data)
                    else:
                        response = Response.json(
                            {"error": "Route not found"},
                            404
                        )
                    self._send_response(response)
                    return

                # 7. Assign dynamic path parameters
                request.path_params = route_data

                # 8. Execute endpoint handler
                try:
                    result = handler(request)
                    response = Response.from_result(result)

                except Exception:
                    logger.exception(
                        "Request handler failed: %s %s",
                        request.method,
                        request.path
                    )

                    response = Response.json(
                        {"error": "Internal server error"},
                        500
                    )

                # 9. Send HTTP response
                self._send_response(response)

            # Send HTTP response
            def _send_response(self, response):
                self.send_response(response.status_code)
                headers = dict(response.headers)
                headers.setdefault(
                    "Content-Length",
                    str(len(response.body))
                )

                headers.setdefault(
                    "X-Content-Type-Options",
                    "nosniff"
                )

                for name, value in headers.items():
                    self.send_header(name, value)

                self.end_headers()

                if self.command != "HEAD" and response.body:
                    self.wfile.write(response.body)

            # HTTP methods
            def do_GET(self):
                self._dispatch()

            def do_POST(self):
                self._dispatch()

            def do_PUT(self):
                self._dispatch()

            def do_PATCH(self):
                self._dispatch()

            def do_DELETE(self):
                self._dispatch()

            def do_HEAD(self):
                self._dispatch()

            def do_OPTIONS(self):
                self._dispatch()

            # Logging
            def log_message(self, format_string, *args):
                logger.info(
                    "%s - %s",
                    self.address_string(),
                    format_string % args
                )

        return Handler

    # Start server
    def start(self):

        handler = self._create_handler_class()

        self._server = ThreadingHTTPServer(
            (self.host, self.port),
            handler
        )

        logger.info(
            "CloudBerry started at http://%s:%s",
            self.host,
            self.port
        )

        try:
            self._server.serve_forever()

        except KeyboardInterrupt:
            logger.info("Shutdown requested")

        finally:
            self._server.server_close()
            self._server = None
            logger.info("Server stopped")

    # Stop server from another thread
    def stop(self):

        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None

            logger.info("Server stopped")
