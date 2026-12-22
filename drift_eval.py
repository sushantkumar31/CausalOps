"""Seeded synthetic latency stream with gradual load shifts and isolated noise."""
import json
from pathlib import Path
import random
import time
from detectors import Monitor


def experiment():
    results=[]
    for seed in (14,39,80,115,168):
        rng=random.Random(seed)
        detector=Monitor()
        for index in range(360):
            baseline=20+min(45,max(0,index-60)*.25)
            fault=90<=index<108 or 200<=index<218 or 300<=index<318
            missing=index in (65,135,202,271)
            jitter=75 if index in (31,80,142,163,225,253,340) else 0
            ms=max(0,baseline+rng.gauss(0,3)+jitter+(65 if fault else 0))
            t=time.perf_counter_ns()
            observation=detector.update(ms,0 if missing else 200)
            us=(time.perf_counter_ns()-t)/1000
            results.append(dict(seed=seed,index=index,ms=ms,missing=missing,fault=fault,
                                flags=dict(observation.get('flags',{}),sustained=observation['alert']),us=us))
    return results


def summarize(rows):
    summary={}
    for key in ('static','moving','zscore','mad','ewma','sustained'):
        truth=[r for r in rows if r["fault"]]
        tp=sum(r["flags"].get(key,False) for r in truth)
        fp=sum(r["flags"].get(key,False) for r in rows if not r["fault"])
        delays=[]
        for seed in sorted({r["seed"] for r in rows}):
            for start in (90,200,300):
                detected=[r['index']-start for r in truth if r['seed']==seed
                          and start<=r['index']<start+18 and r['flags'].get(key)]
                if detected:
                    delays.append(min(detected))
        summary[key]=dict(precision=tp/max(1,tp+fp),recall=tp/len(truth),
                          f1=2*tp/(len(truth)+tp+fp),false_alarm=fp/(len(rows)-len(truth)),
                          false_positives=fp,detected_episodes=len(delays),
                          mean_delay_samples=sum(delays)/len(delays) if delays else None)
    return summary


if __name__=='__main__':
    rows=experiment()
    dest=Path("drift_runs")/str(time.time_ns())
    dest.mkdir(parents=True)
    (dest/"samples.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    stats=summarize(rows)
    (dest/"summary.json").write_text(json.dumps(stats,indent=2))
    print(dest,stats)
