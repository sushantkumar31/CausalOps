import unittest

from telemetry import metrics, normalize


class TelemetryBoundaries(unittest.TestCase):
    def test_invalid_span_references(self):
        for field in ("parent", "span"):
            row = dict(parent=None, span="a" * 16)
            row[field] = []
            with self.subTest(field=field), self.assertRaises(ValueError):
                normalize([row])

    def test_percentiles_require_samples(self):
        rows = [dict(service="gateway", code=200, ms=i, event="ok", cpu_ms=None)
                for i in range(1, 101)]
        partial = metrics(rows[:19])["gateway"]
        self.assertIsNone(partial["p95_ms"])
        self.assertIsNone(partial["cpu_ms"])
        full = metrics(rows)["gateway"]
        self.assertEqual([full[k] for k in ("p50_ms", "p95_ms", "p99_ms")], [50, 95, 99])
