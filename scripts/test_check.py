"""Exercise the public CLI with synthetic local data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).with_name("check.py")


class ArchitectTests(unittest.TestCase):
    def evaluate(self, text):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "input.json"
            src.write_text(text, encoding="utf-8")
            return subprocess.run([sys.executable, "-I", str(CHECK), "--input", str(src)],
                                  capture_output=True, text=True, timeout=10)

    def request(self, option):
        return json.dumps({"options": [option, {"id": "B", "cost": 5, "latency_ms": 10}],
                           "budget": 5, "max_ms": 10})

    def test_missing_latency_above_budget(self):
        p = self.evaluate(self.request({"id": "A", "cost": 6}))
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, "")

    def test_invalid_option(self):
        for option in (None, {}, "invalid", {"id":"A","latency_ms":2},
                       {"id":"B","cost":6,"latency_ms":1},
                       {"id":" ","cost":2,"latency_ms":2}):
            with self.subTest(option=option):
                self.assertEqual(self.evaluate(self.request(option)).returncode, 2)

    def test_invalid_numbers_even_when_excluded(self):
        for value in (None, True, "2", -1, float("inf"), float("nan")):
            with self.subTest(value=value):
                p = self.evaluate(self.request({"id":"A","cost":6,"latency_ms":value}))
                self.assertEqual(p.returncode, 2)

    def test_duplicate_keys(self):
        raw = self.request({"id":"A","cost":5,"latency_ms":10})
        self.assertEqual(self.evaluate('{"budget":0,' + raw[1:]).returncode, 2)

    def test_boundaries_and_exclusions(self):
        for cost, latency, expected in [(5,10,["A","B"]), (6,10,["B"]), (5,11,["B"]), (0,0,["A","B"])]:
            with self.subTest(cost=cost, latency=latency):
                p = self.evaluate(self.request({"id":"A","cost":cost,"latency_ms":latency}))
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(json.loads(p.stdout), {"feasible":expected})


if __name__ == "__main__":
    unittest.main()
