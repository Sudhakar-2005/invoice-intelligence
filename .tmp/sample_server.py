import functools
import http.server

ROOT = r"D:\invoice-intelligence\backend\data\invoices"


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()


http.server.ThreadingHTTPServer(
    ("127.0.0.1", 8765), functools.partial(Handler, directory=ROOT)
).serve_forever()
