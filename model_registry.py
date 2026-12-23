"""Versioned inventory of CausalOps detector configurations."""
MODELS = {
    "statistical-v1": {"role": "active", "signals": ["HTTP status", "latency deviation"]},
    "isolation-forest-v1": {"role": "offline", "evaluation": "/evaluation/paired"},
    "cpu-autoencoder-v1": {"role": "offline", "runner": "cpu_eval.py"},
}
