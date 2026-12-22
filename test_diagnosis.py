import json
from pathlib import Path
import unittest
from unittest.mock import patch

from diagnosis import diagnose
from engine import Lab
from multi_eval import CONDITIONS, corrupt, metrics, summarize


class DiagnosisTests(unittest.TestCase):
    def setUp(self):
        self.lab = Lab(":memory:")
        self.addCleanup(self.lab.db.close)

    def test_shared_dependency_counted_once(self):
        self.lab.inject("storage", "config")
        self.lab.tick("orders")
        self.lab.tick("users")
        result=self.lab.diagnosis()
        self.assertEqual(result["roots"],["storage"])
        self.assertEqual(set(result["evidence"]["storage"]),{"orders","users"})
        self.assertEqual(len(self.lab.read("incidents")),1)

    def test_same_path_two_sources(self):
        self.lab.inject("storage","pool")
        self.lab.inject("orders","config")
        self.lab.tick("orders")
        self.assertEqual(set(self.lab.diagnosis()["roots"]),{"storage","orders"})
        cases={i["target"]:i for i in self.lab.read("incidents")}
        self.assertEqual(len(cases),2)
        self.assertEqual(self.lab.recover(cases["storage"]["id"],True)["state"],"Escalated")
        self.assertIn("orders",self.lab.faults)

    def test_expired_window(self):
        self.lab.tick("users")
        self.assertEqual(self.lab.diagnosis()["state"],"healthy")
        with patch("engine.time.monotonic",return_value=1e15):
            self.assertEqual(self.lab.diagnosis()["state"],"abstained")

    def test_missing_only_has_no_action(self):
        self.lab.inject("inventory","missing")
        self.lab.tick("orders")
        self.lab.tick("orders")
        case,=self.lab.read("incidents")
        self.assertEqual(case["diagnosis"]["state"],"abstained")
        self.assertEqual(case["state"],"Escalated")
        self.assertRaises(ValueError,self.lab.recover,case["id"],True)

    def test_partial_diagnosis(self):
        self.lab.inject("users","unavailable")
        self.lab.inject("inventory","config")
        orders=[r for r in self.lab.request("orders") if r["service"]!="inventory"]
        result=diagnose({"orders":orders,"users":self.lab.request("users")})
        self.assertEqual(result["roots"],["users"])
        self.assertEqual(result["state"],"partial")
        self.assertIn("orders/inventory",result["gaps"])

    def test_denominators(self):
        report=metrics([dict(truth=["a","b"],roots=[]),dict(truth=["c","d"],roots=["d","c"])])
        self.assertEqual((report["exact"],report["abstention"],report["answered_exact"]),(.5,.5,1))
        self.assertEqual(report["fn"],2)

    def test_replay_all_cases(self):
        path=Path(__file__).parent/"multi_runs"/"1797946725934084700"
        cases=[json.loads(line) for line in (path/"cases.jsonl").read_text().splitlines()]
        predictions=[json.loads(line) for line in (path/"predictions.jsonl").read_text().splitlines()]
        self.assertEqual(len(cases),30)
        self.assertEqual(len(predictions),150)
        self.assertEqual(len({(r["seed"],tuple(r["truth"])) for r in cases}),30)
        for i,case in enumerate(cases):
            for j,condition in enumerate(CONDITIONS):
                inputs=corrupt(case["paths"],condition,case["noise_seed"])
                actual=diagnose(inputs)
                expected=predictions[i*len(CONDITIONS)+j]
                self.assertEqual(expected["truth"],case["truth"])
                self.assertEqual(expected["condition"],condition)
                self.assertEqual(expected["top_two"],[x["service"] for x in actual["ranking"][:2]])
                for key in actual:
                    self.assertEqual(actual[key],expected[key])
        self.assertEqual(summarize(predictions),json.loads((path/"summary.json").read_text()))
