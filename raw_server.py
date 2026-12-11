from http.server import BaseHTTPRequestHandler,HTTPServer

class GetMethod(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type","text/html")
        self.end_headers()

        responses = f"<h1>GET Request Received</h1><p>Path: {self.path}</h1>"
        self.wfile.write(responses.encode("utf-8"))

    
if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1",8000),GetMethod)
    print("server running")
    server.serve_forever()
