import http.client
import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from oss_library.server import create_server


class RootRouteTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server("127.0.0.1", 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_get_root_indicates_ok(self) -> None:
        deadline = time.time() + 2
        last_error: Exception | None = None
        while time.time() < deadline:
            connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=2)
            try:
                connection.request("GET", "/")
                response = connection.getresponse()
                body = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertEqual(body, '{"status":"ok"}')
                return
            except OSError as error:
                last_error = error
                time.sleep(0.02)
            finally:
                connection.close()
        raise AssertionError(last_error)


if __name__ == "__main__":
    unittest.main()
