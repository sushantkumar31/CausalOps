"""Perform post-recovery HTTP probes in a short-lived verifier process."""
import json
import sys
import uuid


def probe_plan(target):
    route = "users" if target == "users" else "orders"
    probes = [(target, route), ("gateway", route)]
    if target in ("storage", "gateway"):
        probes.append(("gateway", "users"))
    return list(dict.fromkeys(probes))


def main():
    from diagnosis import PATHS
    from services import invoke

    payload = json.load(sys.stdin)
    rows = []
    for root, route in probe_plan(payload["target"]):
        trace = uuid.uuid4().hex
        spans = invoke(payload["ports"], payload["token"], root, route,
                       payload["faults"], trace)
        chain = PATHS[route]
        expected = tuple(reversed(chain[chain.index(root):]))
        if all(span["code"] == 200 for span in spans) and tuple(span["service"] for span in spans) != expected:
            raise ValueError("Incomplete healthy verification trace")
        spans[-1]["parent"] = None
        rows.extend(spans)
    json.dump(rows, sys.stdout)


if __name__ == "__main__":
    main()
