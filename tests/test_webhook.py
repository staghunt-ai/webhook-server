import http.client
import os
import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from oss_library.server import DEFAULT_HOST, DEFAULT_PORT, create_server, listen_on


class WebhookServerTest(unittest.TestCase):
    def setUp(self) -> None:
        self._previous_message = os.environ.get("APP_SECRET_MESSAGE")
        os.environ["APP_SECRET_MESSAGE"] = "test-reply"
        self.server = create_server("127.0.0.1", 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        self._request("GET", "/health")

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        if self._previous_message is None:
            os.environ.pop("APP_SECRET_MESSAGE", None)
        else:
            os.environ["APP_SECRET_MESSAGE"] = self._previous_message

    def _request(self, method: str, path: str, body: bytes | None = None) -> tuple[int, str]:
        deadline = time.time() + 2
        last_error: Exception | None = None
        while time.time() < deadline:
            connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=2)
            try:
                connection.request(method, path, body=body)
                response = connection.getresponse()
                payload = response.read().decode("utf-8")
                return response.status, payload
            except OSError as error:
                last_error = error
                time.sleep(0.02)
            finally:
                connection.close()
        raise AssertionError(last_error)

    def test_listens_on_all_interfaces_port_8080(self) -> None:
        self.assertEqual(DEFAULT_HOST, "0.0.0.0")
        self.assertEqual(DEFAULT_PORT, 8080)
        saved = {key: os.environ.get(key) for key in ("SAMPLE_HOST", "SAMPLE_PORT")}
        try:
            os.environ.pop("SAMPLE_HOST", None)
            os.environ.pop("SAMPLE_PORT", None)
            self.assertEqual(listen_on(), ("0.0.0.0", 8080))
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_get_root_indicates_ok(self) -> None:
        status, body = self._request("GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(body, '{"status":"ok"}')

    def test_get_health_indicates_ok(self) -> None:
        status, body = self._request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, '{"status":"ok"}')
        status, body = self._request("GET", "/health?check=1")
        self.assertEqual(status, 200)
        self.assertIn("ok", body)

    def test_post_returns_secret_message_for_any_body(self) -> None:
        status, body = self._request("POST", "/", body=b"")
        self.assertEqual(status, 200)
        self.assertEqual(body, "test-reply")

        status, body = self._request("POST", "/webhook", body=b'{"event":"ping"}')
        self.assertEqual(status, 200)
        self.assertEqual(body, "test-reply")

        status, body = self._request("POST", "/hook")
        self.assertEqual(status, 200)
        self.assertEqual(body, "test-reply")

        os.environ["APP_SECRET_MESSAGE"] = "next-reply"
        status, body = self._request("POST", "/health", body=b"")
        self.assertEqual(status, 200)
        self.assertEqual(body, "next-reply")


if __name__ == "__main__":
    unittest.main()
