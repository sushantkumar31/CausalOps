import json,random,time,platform,statistics,os
from pathlib import Path
from engine import Lab,GRAPH,WEIGHTS,rank,detect
import sklearn
from sklearn.ensemble import IsolationForest

def features(rows):
    return [max(x['ms'] for x in rows),sum(x['code']!=200 for x in rows)/len(rows),
            sum(x['event']=='dependency' for x in rows)]

def measure():
    records=[]
    for seed in [31,42,73]:
        rng=random.Random(seed)
        lab=Lab(':memory:',seed)
        train=[lab.request(rng.choice(['orders','users'])) for _ in range(120)]
        history=sum(train,[])
        model=IsolationForest(n_estimators=48,random_state=seed,n_jobs=1).fit([features(x) for x in train])
        for case in range(60):
            root=rng.choice(list(GRAPH))
            route='users' if root=='users' else 'orders'
            fault=rng.choice(['config','pool','unavailable','latency','timeout']) if case%3 else None
            if fault:
                lab.inject(root,fault,1)
            rows=lab.request(route)
            lab.faults.clear()
            rng.shuffle(rows)
            condition=['clean','missing','noise'][case//20]
            if condition=='missing':
                for row in rows:
                    row['event']=None
                rows.pop()
            if condition=='noise':
                rng.choice(rows)['ms']+=30
            start=time.perf_counter_ns()
            bad=detect(rows,history)
            dt=(time.perf_counter_ns()-start)/1000
            start=time.perf_counter_ns()
            mf=bool(model.predict([features(rows)])[0]<0)
            mt=(time.perf_counter_ns()-start)/1000
            positions={}
            elapsed={}
            if fault:
                for name,keys in [('combined','ADTLH'),('severity','A'),('first','T'),('graph','D'),('log','L')]+[('without '+k,'ADTLH'.replace(k,'')) for k in WEIGHTS]:
                    start=time.perf_counter_ns()
                    order=[x['service'] for x in rank(bad,weights={k:v if k in keys else 0 for k,v in WEIGHTS.items()})]
                    elapsed[name]=(time.perf_counter_ns()-start)/1000
                    positions[name]=order.index(root)+1 if root in order else (0 if order else None)
            records.append(dict(seed=seed,case=case,condition=condition,root=root if fault else None,fault=fault,
                                rows=rows,stat=bool(bad),forest=mf,hybrid=bool(bad) or mf,stat_us=dt,forest_us=mt,
                                positions=positions,rank_us=elapsed))
        lab.db.close()
    Path('raw.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
    result=dict(platform=platform.platform(),python=platform.python_version(),sklearn=sklearn.__version__,cores=os.cpu_count(),count=len(records),ranking={},detection={})
    for k in ['stat','forest','hybrid']:
        tp,fp,fn,tn=[sum((bool(r['fault']),r[k])==pair for r in records) for pair in [(True,True),(False,True),(True,False),(False,False)]]
        result['detection'][k]=dict(precision=tp/max(1,tp+fp),recall=tp/(tp+fn),f1=2*tp/(2*tp+fp+fn),false_alarm=fp/(tn+fp))
    incidents=[r for r in records if r['fault']]
    mean=statistics.mean
    for k in incidents[0]['positions']:
        p=[r['positions'][k] for r in incidents]
        result['ranking'][k]=dict(top1=p.count(1)/len(p),top3=mean(x in (1,2,3) for x in p),
           mrr=mean(1/x if x else 0 for x in p),abstain=p.count(None)/len(p),
           answered=p.count(1)/max(1,len(p)-p.count(None)),mean_us=mean(r['rank_us'][k] for r in incidents),
           **{c:mean(r['positions'][k]==1 for r in incidents if r['condition']==c) for c in ['clean','noise','missing']})
    Path('results.json').write_text(json.dumps(result,indent=2))
    print(result['ranking']['combined'],result['detection'])

if __name__=='__main__':
    measure()
