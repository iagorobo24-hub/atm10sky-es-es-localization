import tempfile
from pathlib import Path
import unittest

from check_translation import ROOT, EXPECTED_KEYS, EXPECTED_SHA, inspect


class IntegrityTests(unittest.TestCase):
    def test_published_artifact(self):
        result = inspect(ROOT / "es_es.snbt")
        self.assertEqual(result["sha"], EXPECTED_SHA)
        self.assertEqual(result["keys"], EXPECTED_KEYS)
        self.assertEqual(result["unique"], EXPECTED_KEYS)
        self.assertEqual(result["duplicates"], [])

    def test_line_endings_and_duplicate_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fixture.snbt"
            fixture = b'{\n\tquest.1.title: "a"\n\tquest.1.title: "b"\n}\n'
            p.write_bytes(fixture)
            first = inspect(p)
            p.write_bytes(fixture.replace(b"\n", b"\r\n"))
            second = inspect(p)
            self.assertEqual(first, second)
            self.assertEqual(first["keys"], 2)
            self.assertEqual(first["unique"], 1)
            self.assertNotEqual(first["sha"], EXPECTED_SHA)

    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fixture.snbt"
            p.write_bytes(b"\xff")
            with self.assertRaises(UnicodeDecodeError):
                inspect(p)


if __name__ == "__main__":
    unittest.main()
