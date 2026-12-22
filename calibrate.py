"""Chronological, non-overlapping HTTP trace windows. Run separately from the dashboard."""
import json
import math
import os
from pathlib import Path
import random
import statistics
import time

from engine import Lab, detect, rank
from services import Cluster


def features(window):
    spans=[r for trace in window for r in trace]
    latency=[r['ms'] for r in spans if r['service']=='gateway']
    return [max(latency,default=0),statistics.mean(latency or [0]),
            sum(r['code']!=200 for r in spans)/max(1,len(spans)),
            max((r['ms'] for r in spans if r['service']=='storage'),default=0),
            sum(r['event']=='dependency' for r in spans),len(spans)]


def quality(labels, predictions):
    tp, fp, fn, tn = [sum((y,p)==pair for y,p in zip(labels,predictions,strict=True))
                      for pair in [(True,True),(False,True),(True,False),(False,False)]]
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/max(1,tp+fp),recall=tp/max(1,tp+fn),
                f1=2*tp/max(1,2*tp+fp+fn),false_alarm=fp/max(1,tn+fp))


def collect(lab,phase,seed,n,kinds):
    rng=random.Random(seed)
    for k in range(n):
        fault=kinds[(k//2)%len(kinds)] if kinds and k%2 else None
        route=rng.choice(['orders','users'])
        target=rng.choice(['gateway','storage',route]+(['inventory'] if route=='orders' else []))
        if fault:
            lab.inject(target,fault,level=1)
        try:
            traces=[lab.request(route) for _ in range(3)]
        finally:
            lab.faults.clear()
        if any(r['event']=='transport' for trace in traces for r in trace):
            raise RuntimeError('Worker unreachable; discard incomplete experiment')
        yield dict(phase=phase,seed=seed,index=k,root=target if fault else None,
                   fault=fault,traces=traces,x=features(traces))


def score(model,records,history,floor):
    t=time.perf_counter()
    scores=-model.score_samples([r['x'] for r in records])
    us=(time.perf_counter()-t)*1e6/len(records)
    for record,score_value in zip(records,scores,strict=True):
        record['score']=float(score_value)
        bad=detect([x for trace in record['traces'] for x in trace],history,floor)
        record['stat']=bool(bad)
        record['ranking']=[x['service'] for x in rank(bad)]
    return us


def evaluate(records,threshold):
    labels=[bool(r['fault']) for r in records]
    predictions=[r['score']>=threshold for r in records]
    stat=[r['stat'] for r in records]
    roots=[r for r in records if r['root']]
    return dict(forest=quality(labels,predictions),stat=quality(labels,stat),
                hybrid=quality(labels,[a or b for a,b in zip(predictions,stat)]),
                ranked_first=sum(r['ranking'][:1]==[r['root']] for r in roots),incidents=len(roots))


def run():
    import sklearn
    from sklearn.ensemble import IsolationForest
    with Cluster() as cluster:
        lab=Lab(':memory:',cluster=cluster)
        train=list(collect(lab,'train',101,48,[]))
        history=[r for window in train for trace in window['traces'] for r in trace]
        model=IsolationForest(n_estimators=64,random_state=101,n_jobs=1).fit([r['x'] for r in train])
        val=list(collect(lab,'validation',202,24,['config','latency']))
        score(model,val,history,lab.floor)
        # Choose maximum validation F1. Prefer fewer false alarms, then a higher cutoff.
        candidates=[r['score'] for r in val]+[1.0]
        def criterion(t):
            stats=evaluate(val,t)['forest']
            return stats['f1'],-stats['fp'],t
        threshold=float(os.getenv('FOREST_THRESHOLD',max(candidates,key=criterion)))
        if not math.isfinite(threshold) or not 0<=threshold<=1:
            raise ValueError('FOREST_THRESHOLD must be between zero and one')
        test=list(collect(lab,'test',303,36,['pool','timeout','unavailable']))
        us=score(model,test,history,lab.floor)
        lab.db.close()
    records=train+val+test
    ids=[trace[0]['trace'] for r in records for trace in r['traces']]
    assert len(set(ids))==len(ids)
    summary=dict(model='http-iforest-v1',sklearn=sklearn.__version__,threshold=threshold,
                 train_windows=len(train),validation=evaluate(val,threshold),test=evaluate(test,threshold),
                 batch_us_per_window=us,unique_traces=len(ids))
    dest=Path('experiments')/str(time.time_ns())
    dest.mkdir(parents=True)
    (dest/'windows.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
    (dest/'summary.json').write_text(json.dumps(summary,indent=2))
    print(dest,summary)


if __name__=='__main__':
    run()
