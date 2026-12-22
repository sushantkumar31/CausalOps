"""Fresh HTTP experiment. Fit and choose thresholds before collecting each test split."""
from pathlib import Path
from collections import Counter
import json
import random
import statistics
import time
from calibrate import features, quality
from engine import Lab, detect, rank, WEIGHTS
from services import Cluster


def run():
    from sklearn.ensemble import IsolationForest
    dest=Path('validation')/str(time.time_ns())
    dest.mkdir(parents=True)
    rows=[]
    used=set()
    with Cluster() as cluster:
        for seed in (421,852,1263):
            lab=Lab(':memory:',seed,cluster)
            rng=random.Random(seed)
            def capture(n,phase,kinds):
                observations=[]
                for j in range(n):
                    route=rng.choice(['orders','users'])
                    target=rng.choice(['gateway','storage',route]+(['inventory'] if route=='orders' else []))
                    kind=kinds[(j//2)%len(kinds)] if kinds and j%2 else None
                    if kind:
                        lab.inject(target,kind,1)
                    traces=[]
                    gap=0 if (j//2)%2 else .05
                    start=time.perf_counter()
                    for k in range(2):
                        if k: time.sleep(gap)
                        trace=lab.request(route)
                        assert trace[0]['trace'] not in used
                        used.add(trace[0]['trace'])
                        if any(r['event']=='transport' for r in trace):
                            raise RuntimeError('worker unavailable')
                        traces.append(trace)
                    lab.faults.clear()
                    observations.append(dict(phase=phase,seed=seed,index=j,gap_ms=gap*1000,
                        elapsed=time.perf_counter()-start,raw=traces,truth=target if kind else None,kind=kind))
                return observations

            train=capture(32,'train',[])
            history=[r for case in train for trace in case['raw'] for r in trace]
            model=IsolationForest(n_estimators=64,n_jobs=1,random_state=seed)
            model.fit([features(r['raw']) for r in train])
            val=capture(16,'validation',['config','latency'])
            scores=-model.score_samples([features(v['raw']) for v in val])
            def criterion(cut):
                m=quality([bool(v['kind']) for v in val],list(scores>=cut))
                return m['f1'],-m['fp'],cut
            threshold=float(max([*scores,1.0],key=criterion))
            prior=Counter()
            for case,score in zip(val,scores):
                case['score']=float(score)
                ranking=rank(detect(sum(case['raw'],[]),history,lab.floor))
                if ranking:
                    prior[ranking[0]['service']]+=1
            prior={k:v/sum(prior.values()) for k,v in prior.items()}
            test=capture(24,'test',['lock','unavailable','timeout','cpu','pool','cascade'])
            for case in test:
                case['threshold']=threshold
                case['prior']=prior
                case['variants']={}
                for condition in ('clean','noise','missing','no_events'):
                    window=[]
                    for trace in case['raw']:
                        observed=[r.copy() for r in trace]
                        if condition=='missing':
                            observed.pop(rng.randrange(len(observed)))
                        if condition=='noise':
                            rng.choice(observed)['ms']+=110
                        if condition=='no_events':
                            for r in observed: r['event']=None
                        rng.shuffle(observed)
                        window.append(observed)
                    bad=detect(sum(window,[]),history,lab.floor)
                    score=float(-model.score_samples([features(window)])[0])
                    orders={}
                    for key in ['ADTLH','A','D','T','L']+['ADTLH'.replace(k,'') for k in WEIGHTS]:
                        weights={k:v if k in key else 0 for k,v in WEIGHTS.items()}
                        orders[key]=[x['service'] for x in rank(bad,prior,weights)]
                    case['variants'][condition]=dict(observed=window,stat=bool(bad),score=score,
                        forest=score>=threshold,orders=orders)
            lab.db.close()
            rows.extend(train+val+test)
            print('finished',seed,flush=True)
    (dest/'windows.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    report=summarize(rows)
    (dest/'summary.json').write_text(json.dumps(report,indent=2))
    print(dest)
    for k,v in report.items():
        if 'stat' in v: print(k,v['stat']['f1'],v['forest']['f1'],v['top1']['ADTLH'],v['seed_range'])


def summarize(rows):
    test=[r for r in rows if r['phase']=='test']
    summary={}
    for condition in test[0]['variants']:
        variants=[r['variants'][condition] for r in test]
        labels=[bool(r['truth']) for r in test]
        roots=[(r['truth'],v['orders'],r['seed']) for r,v in zip(test,variants) if r['truth']]
        top={k:statistics.mean(order[k][:1]==[truth] for truth,order,_ in roots) for k in variants[0]['orders']}
        seeds=[statistics.mean(order['ADTLH'][:1]==[truth] for truth,order,s in roots if s==seed)
               for seed in sorted({s for _,_,s in roots})]
        summary[condition]=dict(stat=quality(labels,[v['stat'] for v in variants]),
                                forest=quality(labels,[v['forest'] for v in variants]),
                                top1=top,seed_range=[min(seeds),max(seeds)],
                                by_gap={str(gap):{k:quality([bool(r['truth']) for r in test if r['gap_ms']==gap],
                                [r['variants'][condition][k] for r in test if r['gap_ms']==gap])
                                for k in ('forest','stat')} for gap in (0,50)})
    return summary


if __name__=='__main__':
    run()
