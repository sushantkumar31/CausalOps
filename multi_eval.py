"""Paired evaluation of simultaneous faults, with raw evidence preserved."""
import itertools
import json
from pathlib import Path
import random
import statistics
import time

from diagnosis import diagnose
from engine import GRAPH, Lab
from services import Cluster

CONDITIONS = ("complete", "no_events", "drop_one", "drop_two", "no_events_drop_one")


def corrupt(paths, condition, seed):
    rng = random.Random(seed)
    result = {}
    for route, rows in paths.items():
        count = 2 if condition == "drop_two" else int("drop_one" in condition)
        indices = set(rng.sample(range(len(rows)), count))
        kept = [dict(r, event=None) if "no_events" in condition else r.copy()
                for j,r in enumerate(rows) if j not in indices]
        rng.shuffle(kept)
        result[route] = kept
    return result


def metrics(records, method="roots"):
    tp = fp = fn = exact = abstain = 0
    for record in records:
        truth, found = set(record["truth"]), set(record[method])
        tp += len(found & truth)
        fp += len(found - truth)
        fn += len(truth - found)
        exact += int(found == truth)
        abstain += int(not found)
    n = len(records)
    return dict(n=n, tp=tp, fp=fp, fn=fn, precision=tp/max(1,tp+fp), recall=tp/max(1,tp+fn),
                f1=2*tp/max(1,2*tp+fp+fn), exact=exact/n, abstention=abstain/n,
                answered_exact=exact/(n-abstain) if abstain<n else None)


def summarize(records):
    summary = {}
    for condition in CONDITIONS:
        cases = [r for r in records if r["condition"]==condition]
        # Resample entire service pairs to keep repeated seeds together.
        groups = {}
        for case in cases:
            groups.setdefault(tuple(case["truth"]), []).append(case)
        groups = list(groups.values())
        rng = random.Random(75)
        bootstrap = sorted(metrics([r for group in rng.choices(groups,k=len(groups)) for r in group])["exact"]
                           for _ in range(1000))
        summary[condition] = dict(**metrics(cases), exact_interval=[bootstrap[24],bootstrap[974]],
                                  top_two=metrics(cases,"top_two"), mean_us=statistics.mean(r["us"] for r in cases))
    return summary


def run():
    dest = Path("multi_runs")/str(time.time_ns())
    dest.mkdir(parents=True)
    results = []
    with Cluster() as cluster, (dest/"cases.jsonl").open("w") as raw:
        lab=Lab(":memory:", cluster=cluster)
        try:
            for seed in (41, 72, 103):
                rng=random.Random(seed)
                for pair in itertools.combinations(GRAPH,2):
                    kinds=rng.sample(["unavailable","config","cascade","lock","pool"],2)
                    for target, kind in zip(pair,kinds):
                        lab.inject(target,kind)
                    paths={route:lab.request(route) for route in ("orders","users")}
                    lab.faults.clear()
                    if any(r["event"]=="transport" for rows in paths.values() for r in rows):
                        raise RuntimeError("Transport failure during capture")
                    noise_seed=rng.randrange(2**31)
                    raw.write(json.dumps(dict(seed=seed,truth=pair,kinds=kinds,paths=paths,noise_seed=noise_seed))+"\n")
                    for condition in CONDITIONS:
                        data=corrupt(paths,condition,noise_seed)
                        start=time.perf_counter_ns()
                        result=diagnose(data,lab.floor)
                        us=(time.perf_counter_ns()-start)/1000
                        results.append(dict(seed=seed,truth=pair,condition=condition,us=us,
                                            top_two=[x["service"] for x in result["ranking"][:2]],**result))
        finally:
            lab.db.close()
    summary=summarize(results)
    (dest/"predictions.jsonl").write_text("".join(json.dumps(r)+"\n" for r in results))
    (dest/"summary.json").write_text(json.dumps(summary,indent=2))
    print(dest)
    for c,m in summary.items():
        print(c,m["exact"],m["f1"],m["abstention"],m["top_two"]["exact"],m["exact_interval"])

if __name__=="__main__":
    run()
