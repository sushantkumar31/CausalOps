import http.client
import json
from pathlib import Path
import sqlite3
import threading
import unittest
from unittest.mock import patch
from app import HTTPServer,Handler,Lab,TOKEN
from detectors import Monitor,rss_bytes
from drift_eval import experiment,summarize


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.lab=Lab(':memory:')
        self.addCleanup(self.lab.db.close)

    def case(self):
        self.lab.inject("storage","config")
        self.lab.tick()
        return self.lab.read("incidents")[0]["id"]

    def test_frozen_baseline(self):
        m=Monitor()
        for _ in range(32):
            m.update(30)
        self.assertEqual(len(m.samples),30)
        self.assertFalse(m.update(130)['alert'])
        self.assertTrue(m.update(130)['alert'])
        self.assertEqual(m.ewma,30)
        self.assertTrue(m.update(0,0)['missing'])
        self.assertFalse(m.update(130)['alert'])
        self.assertTrue(m.update(1,503)['alert'])
        self.assertRaises(ValueError,m.update,float('nan'))
        self.assertRaises(ValueError,Monitor,100,5)
        self.assertTrue(rss_bytes() is None or rss_bytes()>0)

    def test_drift_replay(self):
        expected=json.loads(Path("drift_runs/1797946945106761400/summary.json").read_text())
        self.assertEqual(summarize(experiment()),expected)

    def test_preflight_timeout(self):
        key=self.case()
        with patch('engine.time.monotonic',side_effect=[1,1,1,20]):
            self.assertEqual(self.lab.recover(key,True)['state'],'Escalated')
        self.assertIn('storage',self.lab.faults)

    def test_storage_denied(self):
        key=self.case()
        self.lab.db.execute('pragma query_only=ON')
        self.assertRaises(sqlite3.OperationalError,self.lab.recover,key,True)
        self.assertIn('storage',self.lab.faults)

    def test_retention(self):
        for _ in range(1005):
            self.lab.record('audit','test')
        self.assertEqual(len(self.lab.read('audit',1100)),1000)
        self.assertRaises(ValueError,self.lab.record,'spans','test')

    def test_contract(self):
        server=HTTPServer(('127.0.0.1',0),Handler)
        server.lab=self.lab
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def call(path,data=None,status=200):
            client=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=4)
            try:
                client.request('POST' if data else 'GET',path,json.dumps(data) if data else None,{'X-Lab':TOKEN})
                response=client.getresponse()
                body=response.read()
                self.assertEqual(response.status,status,path)
                return json.loads(body) if 'json' in response.getheader('Content-Type') else body
            finally:
                client.close()
        key=self.case()
        self.assertIn('/recover',call('/openapi.json')['paths'])
        self.assertIn('storage',call('/services'))
        call('/services',dict(service='storage'))
        call('/services',dict(service='host'),400)
        call('/control',dict(paused=1),400)
        call('/control',dict(paused=True))
        call('/recover',dict(id=key,approve=True),400)
        call('/control',dict(paused=False))
        call('/recover',dict(id=key,approve='true'),400)
        self.assertEqual(call('/incidents/'+key)['state'],'Awaiting approval')
        self.assertEqual(len(call('/incidents?limit=1')),1)
        call('/incidents?limit=101',status=400)
        call('/audit?offset=-1',status=400)
        call('/audit?host=a',status=400)
        self.assertTrue(call('/anomalies'))
        self.assertIn(b'causalops_window_requests',call('/prometheus'))
        self.assertIn('sustained',call('/evaluation/drift'))
        self.assertNotIn(b'/recover',call('/recorded'))
        self.assertEqual(call('/recover',dict(id=key,approve=True))['state'],'Resolved')
        self.assertEqual(call('/audit?limit=1')[0]['event'],'Resolved')

    def test_storage_worker_cleanup(self):
        import multiprocessing
        from services import invoke,run_worker
        parent,child=multiprocessing.Pipe()
        with patch("services.signal.signal"):
            t=threading.Thread(target=run_worker,args=("storage","test",child),daemon=True)
            t.start()
            try:
                self.assertTrue(parent.poll(5))
                ports={"storage":parent.recv()}
                parent.send(ports)
                for kind,code in [("lock",409),("pool",503),("cpu",503),("latency",200),(None,200)]:
                    faults={"storage":[kind,1]} if kind else {}
                    row=invoke(ports,"test","storage","orders",faults,"a"*32)[0]
                    self.assertEqual(row["code"],code)
                    self.assertNotEqual(row["event"],"transport")
                    self.assertIsNotNone(row["db_ms"])
                    if kind=="cpu":
                        self.assertGreaterEqual(row["ms"],14)
                    if not kind:
                        self.assertEqual(row["event"],"ok")
                rejected=invoke(ports,"test","storage","orders",{"storage":["cpu",99]},"b"*32)
                self.assertEqual(rejected[0]["event"],"transport")
            finally:
                parent.close()
                t.join(3)
        self.assertFalse(t.is_alive())
