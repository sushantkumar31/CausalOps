import time, json, tempfile, pathlib, statistics, tracemalloc, threading, http.client
from app import HTTPServer,Handler,Lab

class Quiet(Handler):
    def log_message(self,*args):
        pass

with tempfile.TemporaryDirectory() as folder, HTTPServer(('127.0.0.1',0),Quiet) as s:
    path=pathlib.Path(folder)/'test.db'
    s.lab=lab=Lab(path)
    threading.Thread(target=s.serve_forever,daemon=True).start()
    tracemalloc.start()
    cpu=time.process_time()
    start=time.perf_counter()
    def measure(fn,n):
        a=[]
        for _ in range(n):
            t=time.perf_counter()
            fn()
            a.append(round((time.perf_counter()-t)*1000,4))
        return a
    def api():
        c=http.client.HTTPConnection('127.0.0.1',s.server_port,timeout=3)
        c.request('GET','/state')
        assert c.getresponse().read()
        c.close()
    samples=dict(request=measure(lab.request,200),tick=measure(lab.tick,200),api=measure(api,30))
    for n in ['orders','storage','inventory','gateway','users']:
        lab.inject(n,'config')
        lab.tick('users' if n=='users' else 'orders')
    def recover():
        i=next(x for x in lab.read('incidents') if x['state']=='Awaiting approval')
        return lab.recover(i['id'],True)
    samples['recovery']=[]
    for n in ['storage','inventory','orders','users','gateway']:
        i=next(x for x in lab.read('incidents') if x['target']==n)
        t=time.perf_counter()
        result=lab.recover(i['id'],True)
        samples['recovery'].append([n,result['state'],(time.perf_counter()-t)*1000])
    data=dict(cpu_seconds=time.process_time()-cpu,wall_seconds=time.perf_counter()-start,
              peak_python_bytes=tracemalloc.get_traced_memory()[1],db_bytes=path.stat().st_size,
              mean_ms={k:statistics.mean(samples[k]) for k in ['request','tick','api']})
    print(data,samples['recovery'])
    pathlib.Path('performance.json').write_text(json.dumps(dict(data,samples_ms=samples),indent=2))
    s.shutdown()
    lab.db.close()
