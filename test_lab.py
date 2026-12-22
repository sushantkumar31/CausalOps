import unittest,threading,json,urllib.request as web
from app import HTTPServer,Handler,TOKEN
from engine import Lab, FAULTS, ancestors, detect, rank, transition

class Tests(unittest.TestCase):
    def setUp(self):
        self.lab=Lab(':memory:')
        self.addCleanup(self.lab.db.close)

    def incident(self):
        self.lab.inject('inventory','unavailable')
        self.lab.tick()
        self.lab.tick()
        i,=self.lab.read('incidents')
        self.assertEqual(i['ranking'][0]['service'],'inventory')
        return i['id']

    def test_approval(self):
        key=self.incident()
        for value in [None,False,1,'true']:
            self.assertTrue(self.lab.recover(key,value)['dryRun'])
        self.assertEqual(self.lab.recover(key,True)['state'],'Resolved')
        self.assertRaises(ValueError,self.lab.recover,key,True)
        self.assertRaises(ValueError,self.lab.recover,self.incident2(),True)

    def incident2(self):
        self.lab.inject('inventory','config')
        self.lab.tick('orders')
        return self.lab.read('incidents')[0]['id']

    def test_failure(self):
        key=self.incident()
        self.lab.inject('storage','pool')
        self.assertEqual(self.lab.recover(key,True)['state'],'Escalated')

    def test_controls(self):
        for args in [('host','config'),('storage','shell'),('orders','cpu',4),('orders','cpu',2,121)]:
            self.assertRaises(ValueError,self.lab.inject,*args)
        key=self.incident()
        self.lab.faults.clear()
        self.incident2()
        self.assertRaises(ValueError,self.lab.recover,key,True)

    def test_graph(self):
        self.assertEqual(ancestors('a',{'a':['b'],'b':['a'],'c':[]}),{'b'})
        self.assertEqual(rank({}),[])
        self.assertRaises(ValueError,transition,dict(state='Healthy'),'Resolved')

    def test_scenarios(self):
        for kind in FAULTS:
            self.lab.inject('orders',kind,3)
            rows=self.lab.tick('orders')
            self.assertEqual(len(set(r['trace'] for r in rows)),1)
            self.assertTrue(detect(rows,[]),kind)
            self.lab.faults.clear()

    def test_http(self):
        server=HTTPServer(('127.0.0.1',0),Handler)
        server.lab=self.lab
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url='http://127.0.0.1:'+str(server.server_port)
        def get(path):
            with web.urlopen(url+path) as r:
                return r.read()
        self.assertIn(TOKEN.encode(),get('/'))
        self.assertIn(b'storage',get('/shop/orders'))
        req=web.Request(url+'/inject',b'{"service":"storage","fault":"config"}')
        with self.assertRaises(web.HTTPError) as err:
            web.urlopen(req)
        self.assertEqual(err.exception.code,403)
        req.add_header('X-Lab',TOKEN)
        with web.urlopen(req) as res:
            self.assertEqual(res.status,201)
        self.lab.tick()
        self.assertTrue(json.loads(get('/state'))['incidents'])

    def test_restart(self):
        import tempfile,pathlib
        with tempfile.TemporaryDirectory() as folder:
            p=pathlib.Path(folder)/'history.db'
            lab=Lab(p)
            lab.inject('storage','config')
            lab.tick()
            lab.db.close()
            lab=Lab(p)
            self.assertEqual(lab.read('incidents')[0]['state'],'Escalated')
            self.assertTrue(lab.cache)
            lab.db.close()

    def test_expiry(self):
        from unittest.mock import patch
        key=self.incident()
        with patch('engine.time.monotonic',return_value=1e15):
            self.assertRaises(ValueError,self.lab.recover,key,True)
            self.lab.tick()
            self.assertFalse(self.lab.faults)
            self.assertEqual(self.lab.read('incidents')[0]['state'],'Escalated')

    def test_http_recovery(self):
        import http.client
        server=HTTPServer(('127.0.0.1',0),Handler)
        server.lab=self.lab
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def send(path,body=None,headers=None,status=200):
            c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=3)
            c.request('POST' if body else 'GET',path,body,headers or {'X-Lab':TOKEN})
            res=c.getresponse()
            self.assertEqual(res.status,status)
            result=json.loads(res.read())
            c.close()
            return result
        for path in ('/graph','/health','/health/orders','/incidents','/logs','/metrics','/traces','/evaluation','/evaluation/http','/evaluation/multiple','/diagnosis'):
            send(path)
        sample=self.lab.tick('orders')
        trace=sample[0]['trace']
        self.assertEqual(send('/traces/'+trace),sample)
        self.assertEqual(send('/metrics')['orders']['requests'],1)
        self.assertFalse(send('/ingest',json.dumps(sample[::-1]),status=201)['duplicate'])
        self.assertTrue(send('/ingest',json.dumps(sample))['duplicate'])
        self.assertEqual(send('/imports/'+trace),sample)
        sample[0]['code']=503
        send('/ingest',json.dumps(sample),status=400)
        send('/ingest',json.dumps(sample[1:]+[sample[1]]),status=400)
        send('/ingest',json.dumps([dict(sample[0],parent=None,ms=-1)]),status=400)
        self.assertFalse(self.lab.read('incidents'))
        send('/state',headers={'Host':'invalid'},status=403)
        send('/recover','{}',{'X-Lab':TOKEN,'Origin':'https://invalid.example'},403)
        send('/recover','a'*1025,status=413)
        send('/inject','{',status=400)
        send('/invalid',status=404)
        key=self.incident()
        self.assertTrue(send('/recover',json.dumps(dict(id=key)))['dryRun'])
        self.assertEqual(send('/recover',json.dumps(dict(id=key,approve=True)))['state'],'Resolved')
