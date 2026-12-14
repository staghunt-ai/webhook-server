"""HTTP webhook on port 8080.

GET / and GET /health report ok. POST returns APP_SECRET_MESSAGE and stores nothing.
"""

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from oss_library.log import log_json

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8080


def listen_on() -> tuple[str, int]:
    host = os.environ.get("SAMPLE_HOST", DEFAULT_HOST)
    port = int(os.environ.get("SAMPLE_PORT", str(DEFAULT_PORT)))
    return host, port


class ReusableServer(ThreadingHTTPServer):
    allow_reuse_address = True


class WebhookHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] not in ("/", "/health"):
            self.send_response(404)
            self.end_headers()
            return
        self._send(200, b'{"status":"ok"}', "application/json")

    def do_POST(self) -> None:
        self._discard_body()
        message = os.environ.get("APP_SECRET_MESSAGE", "")
        self._send(200, message.encode("utf-8"), "text/plain; charset=utf-8")

    def _discard_body(self) -> None:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            return
        try:
            length = int(raw_length)
        except ValueError:
            return
        if length > 0:
            self.rfile.read(length)

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def create_server(host: str, port: int) -> ReusableServer:
    return ReusableServer((host, port), WebhookHandler)


def main() -> None:
    host, port = listen_on()
    server = create_server(host, port)
    level = os.environ.get("LOG_LEVEL", "info")
    log_json(level, "webhook_listening", host=host, port=port)
    server.serve_forever()


if __name__ == "__main__":
    main()
