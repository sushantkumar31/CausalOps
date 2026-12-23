"""Evaluate route-specific propagation separately from the live ranker."""
import argparse
import json
from pathlib import Path

from diagnosis import PATHS, diagnose
from engine import detect, rank


def rank_paths(window, *, propagation=True, local=True):
    paths = {}
    for trace in window:
        services = {span["service"] for span in trace}
        routes = [route for route in PATHS if route in services]
        if len(routes) == 1:
            paths[routes[0]] = trace

    observed = {}
    for trace in window:
        for span in trace:
            if span["code"] and span["service"] not in observed:
                observed[span["service"]] = span
    scores = rank(detect(list(observed.values()), [], 100))
    local_support = diagnose(paths)["evidence"] if local else {}
    chains = {}
    if propagation:
        for route, trace in paths.items():
            alarms = detect([span for span in trace if span["code"]], [], 100)
            continuous = 0
            for service in PATHS[route]:
                if service not in alarms:
                    continuous = 0
                    continue
                chains[service] = max(chains.get(service, 0), continuous)
                continuous += 1

    return sorted(
        scores,
        key=lambda item: (
            -len(local_support.get(item["service"], {})),
            -chains.get(item["service"], 0),
            -item["score"],
            item["service"],
        ),
    )


def evaluate(source):
    methods = {
        "full": {},
        "no_propagation": {"propagation": False},
        "no_local_evidence": {"local": False},
    }
    counts = {}
    for line in source.read_text(encoding="utf-8").splitlines():
        case = json.loads(line)
        if case["phase"] != "test" or case["truth"] is None:
            continue
        for condition, variant in case["variants"].items():
            totals = counts.setdefault(condition, dict(n=0, baseline=0, **dict.fromkeys(methods, 0)))
            totals["n"] += 1
            totals["baseline"] += variant["orders"]["ADTLH"][:1] == [case["truth"]]
            for name, options in methods.items():
                ranking = rank_paths(variant["observed"], **options)
                totals[name] += bool(ranking and ranking[0]["service"] == case["truth"])
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("windows", type=Path)
    print(json.dumps(evaluate(parser.parse_args().windows), indent=2))
