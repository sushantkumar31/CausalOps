import http.client
import importlib.util
import json
import os
import socket
import threading
import time
import unittest
from unittest.mock import patch
from engine import Lab, observed_event, rank, detect
from services import Cluster


class Audit(unittest.TestCase):
    def test_no_scenario_evidence(self):
        lab=Lab(':memory:')
        self.addCleanup(lab.db.close)
        lab.inject('storage','config')
        rows=lab.request()
        self.assertFalse(any(set(r)&{'fault','target','root','generation','scenario'} for r in rows))
        original=rank(detect(rows,[]))
        altered=[dict(r,fault='latency',root='users',target='gateway') for r in rows]
        self.assertEqual(original,rank(detect(altered,[])))
        self.assertEqual(observed_event(502,3,[dict(code=500,ms=2)],100),'dependency')
        self.assertEqual(observed_event(200,160,[dict(code=200,ms=155)],100),'dependency')

    def test_no_longer_failing(self):
        lab=Lab(':memory:')
        self.addCleanup(lab.db.close)
        normal=lab.request()
        lab.inject('gateway','config')
        lab.tick()
        with patch.object(lab,'request',return_value=normal):
            result=lab.recover(lab.read('incidents')[0]['id'],True)
        self.assertEqual(result['state'],'Escalated')
        self.assertIn('gateway',lab.faults)

    @unittest.skipUnless(importlib.util.find_spec('fastapi') and importlib.util.find_spec('uvicorn'),'API extra')
    def test_asgi(self):
        from asgi import create_app,TOKEN
        import uvicorn
        with Cluster() as cluster, socket.socket() as sock:
            lab=Lab(':memory:',cluster=cluster)
            sock.bind(('127.0.0.1',0))
            port=sock.getsockname()[1]
            server=uvicorn.Server(uvicorn.Config(create_app(lab),proxy_headers=False,log_level='error'))
            worker=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)
            worker.start()
            try:
                for _ in range(150):
                    if server.started: break
                    time.sleep(.02)
                self.assertTrue(server.started)
                def call(path,body=None,status=200,token=TOKEN):
                    c=http.client.HTTPConnection('127.0.0.1',port,timeout=5)
                    try:
                        c.request('POST' if body else 'GET',path,json.dumps(body) if body else None,{'X-Lab':token})
                        res=c.getresponse()
                        content=res.read()
                        self.assertEqual(res.status,status,path)
                        return json.loads(content) if 'application/json' in res.getheader('content-type') else content
                    finally:
                        c.close()
                self.assertIn(b'CausalOps',call('/'))
                call('/inject',{'service':'users','fault':'config'},403,'bad')
                call('/inject',{'service':'inventory','fault':'config'},201)
                self.assertEqual(len(call('/shop/orders',status=502)),4)
                key=call('/incidents?limit=1')[0]['id']
                self.assertTrue(call('/recover',dict(id=key))['dryRun'])
                self.assertEqual(call('/recover',dict(id=key,approve=True))['state'],'Resolved')
                self.assertIn('/recover',call('/openapi.json')['paths'])
                call('/recover',dict(id=key,approve=True),400)
            finally:
                server.should_exit=True
                worker.join(5)
                lab.db.close()

    @unittest.skipUnless(importlib.util.find_spec('opentelemetry'),'SDK extra')
    def test_sdk(self):
        from tracing_sdk import Tracing
        tracer=Tracing('test',True)
        with tracer.server('00-'+'a'*32+'-'+'b'*16+'-01','orders') as (span,_):
            pass
        self.assertEqual(tracer.finished[-1].context.span_id,int(span,16))
        self.assertEqual(tracer.finished[-1].parent.span_id,int('b'*16,16))
        tracer.close()
        with patch.dict(os.environ,LAB_OTEL='1'),Cluster() as cluster:
            lab=Lab(':memory:',cluster=cluster)
            self.addCleanup(lab.db.close)
            rows=lab.request()
            self.assertEqual(len(rows),4)
            self.assertTrue(all(r['sdk'] for r in rows))
            self.assertEqual(len({r['trace'] for r in rows}),1)
            for before,after in zip(rows,rows[1:]):
                self.assertEqual(before['parent'],after['span'])

    def test_paired_holdout(self):
        from pathlib import Path
        from validation_suite import summarize
        folder=Path("validation/1797948056423033100")
        rows=[json.loads(s) for s in (folder/"windows.jsonl").read_text().splitlines()]
        ids=[trace[0]["trace"] for case in rows for trace in case["raw"]]
        self.assertEqual(len(ids),432)
        self.assertEqual(len(set(ids)),432)
        self.assertEqual(summarize(rows),json.loads((folder/"summary.json").read_text()))
        for seed in (421,852,1263):
            subset=[r for r in rows if r["seed"]==seed]
            self.assertEqual([r["phase"] for r in subset],["train"]*32+["validation"]*16+["test"]*24)
            self.assertTrue(all(not r["kind"] for r in subset[:32]))
            self.assertFalse({r["kind"] for r in subset[32:48] if r["kind"]}&{r["kind"] for r in subset[48:]})
            for r in subset[48:]:
                for data in r["variants"].values():
                    self.assertEqual(data["forest"],data["score"]>=r["threshold"])
                    self.assertEqual({t[0]["trace"] for t in r["raw"]},{t[0]["trace"] for t in data["observed"]})
                    self.assertFalse(any("truth" in s or "kind" in s or "fault" in s for t in data["observed"] for s in t))
