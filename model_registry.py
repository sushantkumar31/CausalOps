"""Versioned inventory of CausalOps detector configurations."""
MODELS = {
    "statistical-v1": {"role": "active", "signals": ["HTTP status", "latency deviation"]},
    "isolation-forest-v1": {"role": "offline", "evaluation": "/evaluation/paired"},
    "cpu-autoencoder-v1": {"role": "offline", "runner": "cpu_eval.py"},
}

def inventory(base):
    import hashlib
    import json
    from statistics import mean

    result = dict(models=MODELS, drift="/evaluation/drift", signals="/services")
    artifact = base / "docs" / "cpu-evaluation.json"
    if artifact.is_file():
        data = artifact.read_bytes()
        reports = json.loads(data)["reports"]
        conditions = dict.fromkeys(row["condition"] for row in reports)
        result.update(
            cpu_f1={condition: {
                model: mean(row[model]["f1"] for row in reports if row["condition"] == condition)
                for model in ("statistical", "forest", "autoencoder")
            } for condition in conditions},
            source=dict(run=51313578239, artifact=17653203326,
                        sha256=hashlib.sha256(data).hexdigest(),
                        seeds=sorted({row["seed"] for row in reports})),
        )
    return result
