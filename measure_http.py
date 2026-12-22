"""Compare simulated and loopback traces in disposable databases."""
import json
from pathlib import Path
import time
from statistics import median
from engine import Lab
from services import Cluster

def trial(cluster):
    lab=Lab(":memory:",cluster=cluster)
    times=[]
    try:
        for _ in range(60):
            start=time.perf_counter()
            rows=lab.tick()
            times.append((time.perf_counter()-start)*1000)
            assert all(r['code']==200 for r in rows)
        healthy_alerts=len(lab.read('incidents'))
        outcomes=[]
        for name,fault in zip(['inventory','users','orders','storage','gateway'],
                              ['unavailable','config','latency','pool','timeout']):
            lab.inject(name,fault)
            lab.tick('users' if name=='users' else 'orders')
            case=next(i for i in lab.read('incidents') if i['target']==name and i['state']=='Awaiting approval')
            t=time.perf_counter()
            result=lab.recover(case['id'],True)
            outcomes.append(dict(service=name,fault=fault,first=case['ranking'][0]['service'],
                                 state=result['state'],elapsed_ms=(time.perf_counter()-t)*1000,
                                 probes=result['after']))
        return dict(median_ms=median(times),p95_ms=sorted(times)[56],healthy_alerts=healthy_alerts,
                    times_ms=times, recovery=outcomes)
    finally:
        lab.db.close()

if __name__=='__main__':
    results={'local':trial(None)}
    with Cluster() as cluster:
        results['http']=trial(cluster)
    for mode,r in results.items():
        print(mode,r['median_ms'],r['p95_ms'],r['healthy_alerts'],[x['state'] for x in r['recovery']])
    Path('http_benchmark.json').write_text(json.dumps(results,indent=2))
