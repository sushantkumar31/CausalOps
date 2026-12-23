"""Optional CPU autoencoder on the existing disjoint HTTP windows."""
import argparse
import json
from pathlib import Path
import time

from calibrate import features, quality


def evaluate(rows):
    import torch

    torch.set_num_threads(1)
    reports = []
    for seed in sorted({row["seed"] for row in rows}):
        torch.manual_seed(seed)
        split = {phase: [row for row in rows if row["phase"] == phase and row["seed"] == seed]
                 for phase in ("train", "validation", "test")}
        trace_ids = {phase: [trace[0]["trace"] for row in cases for trace in row["raw"]]
                     for phase, cases in split.items()}
        ids = sum(trace_ids.values(), [])
        if len(ids) != len(set(ids)) or any(row["truth"] for row in split["train"]):
            raise ValueError("Training data must be healthy with disjoint traces")
        train = torch.tensor([features(row["raw"]) for row in split["train"]])
        mean = train.mean(0)
        std = train.std(0, unbiased=False).clamp_min(0.1)
        train = (train - mean) / std
        model = torch.nn.Sequential(torch.nn.Linear(6, 3), torch.nn.Tanh(), torch.nn.Linear(3, 6))
        optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
        for _ in range(100):
            optimizer.zero_grad()
            (model(train) - train).square().mean().backward()
            optimizer.step()

        @torch.no_grad()
        def scores(windows):
            data = (torch.tensor([features(window) for window in windows]) - mean) / std
            return (model(data) - data).square().mean(1).tolist()

        validation = scores([row["raw"] for row in split["validation"]])
        labels = [bool(row["truth"]) for row in split["validation"]]

        def objective(cutoff):
            report = quality(labels, [v >= cutoff for v in validation])
            return report["f1"], -report["fp"], cutoff

        cutoff = max([*validation, max(validation) + 1], key=objective)
        cases = split["test"]
        actual = [bool(row["truth"]) for row in cases]
        for condition in cases[0]["variants"]:
            variants = [row["variants"][condition] for row in cases]
            started = time.perf_counter()
            predicted = scores([variant["observed"] for variant in variants])
            elapsed = time.perf_counter() - started
            reports.append(dict(seed=seed, condition=condition, cutoff=cutoff, n=len(cases),
                                batch_microseconds=elapsed * 1e6,
                                autoencoder=quality(actual, [v >= cutoff for v in predicted]),
                                forest=quality(actual, [v["forest"] for v in variants]),
                                statistical=quality(actual, [v["stat"] for v in variants])))
    return dict(model="cpu-autoencoder-v1", parameters=45, reports=reports)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("windows", type=Path)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.windows.read_text(encoding="utf-8").splitlines()]
    print(json.dumps(evaluate(rows), indent=2))
