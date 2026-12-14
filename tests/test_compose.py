import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ComposePortTest(unittest.TestCase):
    def test_sample_does_not_bind_the_host_port(self) -> None:
        text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertNotIn("${SAMPLE_PORT:-8080}:${SAMPLE_PORT:-8080}", text)
