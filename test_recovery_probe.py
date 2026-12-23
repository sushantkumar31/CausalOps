from subprocess import TimeoutExpired
import unittest
from unittest.mock import patch

from engine import Lab
from services import Cluster


class IndependentRecovery(unittest.TestCase):
    def test_real_probes_and_duplicate(self):
        with Cluster() as cluster:
            lab = Lab(":memory:", cluster=cluster)
            self.addCleanup(lab.db.close)
            lab.inject("inventory", "config")
            lab.tick("orders")
            key = lab.read("incidents")[0]["id"]
            result = lab.recover(key, True)
            self.assertEqual(result["state"], "Resolved")
            self.assertEqual(result["verification"], "worker-http-subprocess")
            self.assertEqual({span["service"] for span in result["after"]},
                             {"inventory", "storage", "orders", "gateway"})
            with self.assertRaises(ValueError):
                lab.recover(key, True)

    def test_timeout_escalates(self):
        with Cluster() as cluster:
            lab = Lab(":memory:", cluster=cluster)
            self.addCleanup(lab.db.close)
            lab.inject("inventory", "config")
            lab.tick("orders")
            key = lab.read("incidents")[0]["id"]
            with patch.object(cluster, "verify_recovery", side_effect=TimeoutExpired("probe", 0)):
                result = lab.recover(key, True)
            self.assertEqual(result["state"], "Escalated")
            self.assertEqual(result["after"], [])
            self.assertIn("timed out", result["verification_error"])
