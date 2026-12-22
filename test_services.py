import http.client
import os
import unittest
from services import Cluster
from engine import Lab
from telemetry import validate_trace

class DistributedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cluster=cls.enterClassContext(Cluster())

    def setUp(self):
        self.lab=Lab(':memory:',cluster=self.cluster)
        self.addCleanup(self.lab.db.close)

    def test_chain(self):
        orders=self.lab.tick('orders')
        users=self.lab.tick('users')
        self.assertEqual([r['service'] for r in orders],['storage','inventory','orders','gateway'])
        self.assertEqual([r['service'] for r in users],['storage','users','gateway'])
        self.assertEqual(len({r['pid'] for r in orders+users}|{os.getpid()}),6)
        self.assertNotEqual(orders[0]['trace'],users[0]['trace'])
        self.assertIsNotNone(orders[0]['db_ms'])
        self.assertEqual(self.lab.read('spans')[0],users[-1])
        validate_trace(orders,orders[0]['trace'],'gateway')
        for invalid in [dict(ms=float('nan')),dict(parent=None),dict(code=1000),dict(service='users'),dict(span=orders[1]['span'])]:
            with self.assertRaises(ValueError):
                validate_trace([dict(orders[0],**invalid)]+orders[1:],orders[0]['trace'],'gateway')

    def test_worker_auth(self):
        c=http.client.HTTPConnection('127.0.0.1',self.cluster.ports['storage'],timeout=3)
        self.addCleanup(c.close)
        c.request("POST","/orders","{}")
        self.assertEqual(c.getresponse().status,403)

    def test_recovery(self):
        self.lab.inject('inventory','unavailable')
        rows=self.lab.tick('orders')
        self.assertEqual([r['code'] for r in rows],[200,503,502,502])
        incident=self.lab.read('incidents')[0]
        self.assertEqual(incident['ranking'][0]['service'],'inventory')
        self.assertTrue(self.lab.recover(incident['id'])['dryRun'])
        result=self.lab.recover(incident['id'],True)
        self.assertEqual(result['state'],'Resolved',result['after'])
        self.assertEqual(len({r['trace'] for r in result['after']}),2)

    def test_independent_approvals(self):
        self.lab.inject("inventory","config")
        self.lab.inject("users","unavailable")
        self.lab.tick("users")
        self.lab.tick("orders")
        self.assertEqual(set(self.lab.diagnosis()["roots"]),{"inventory","users"})
        cases={i["target"]:i for i in self.lab.read("incidents")}
        self.assertEqual(set(cases),{"users","inventory"})
        self.assertEqual(self.lab.recover(cases["users"]["id"],True)["state"],"Resolved")
        self.assertEqual(set(self.lab.faults),{"inventory"})
        self.lab.tick("orders")
        self.assertEqual(self.lab.diagnosis()["roots"],["inventory"])
        self.assertTrue(self.lab.recover(cases["inventory"]["id"])["dryRun"])

    def test_unreachable(self):
        # Close only this test's dedicated users worker through its control pipe.
        with Cluster() as isolated:
            self.lab.cluster=isolated
            proc,pipe=isolated.workers['users']
            pipe.send(None)
            pipe.close()
            proc.join(3)
            self.assertFalse(proc.is_alive())
            rows=self.lab.tick('users')
            self.assertEqual(rows[0]['event'],'transport')
            self.assertEqual(rows[-1]['code'],502)
            i=self.lab.read('incidents')[0]
            self.assertEqual(i['state'],'Escalated')
            self.assertRaises(ValueError,self.lab.recover,i['id'],True)

class EvaluationTests(unittest.TestCase):
    def test_disjoint_windows(self):
        from calibrate import features, quality
        from pathlib import Path
        import json
        path=Path(__file__).parent/'experiments'/'1797946534402475000'
        windows=[json.loads(line) for line in (path/'windows.jsonl').read_text().splitlines()]
        summary=json.loads((path/'summary.json').read_text())
        self.assertEqual([r['phase'] for r in windows],['train']*48+['validation']*24+['test']*36)
        self.assertEqual(len({t[0]['trace'] for w in windows for t in w['traces']}),324)
        self.assertTrue(all(w['fault'] is None for w in windows[:48]))
        self.assertFalse({w['fault'] for w in windows[:72] if w['fault']}&{w['fault'] for w in windows[72:]})
        for w in windows:
            self.assertEqual(features(w['traces']),w['x'])
        test=windows[72:]
        labels=[bool(w['fault']) for w in test]
        self.assertEqual(quality(labels,[w['score']>=summary['threshold'] for w in test]),summary['test']['forest'])
        self.assertEqual(quality(labels,[w['stat'] for w in test]),summary['test']['stat'])
