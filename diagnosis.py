"""Correlate the latest commerce paths without reading scenario controls."""
from engine import detect, rank

PATHS = {
    "users": ("gateway", "users", "storage"),
    "orders": ("gateway", "orders", "inventory", "storage"),
}


def diagnose(paths, floor=100):
    """Input is one observed trace per route, in any span order."""
    bad, evidence = {}, {}
    gaps, uncertain, traces = [], [], []
    for route, rows in paths.items():
        chain = PATHS[route]
        by_name = {r["service"]: r for r in rows if r["code"] != 0}
        if rows:
            traces.append(rows[0]["trace"])
        alarms = detect(list(by_name.values()), [], floor)
        for index, name in enumerate(chain):
            row = by_name.get(name)
            if not row:
                gaps.append(f"{route}/{name}")
                continue
            if name not in alarms:
                continue
            if name not in bad or (row["event"] == "local" and bad[name]["event"] != "local"):
                bad[name] = alarms[name]
            child = chain[index+1] if index+1 < len(chain) else None
            downstream = by_name.get(child)
            reason = None
            if row["event"] == "transport":
                uncertain.append(f"{name} unreachable from caller")
            elif row["event"] == "local":
                reason = "Local error or delay recorded"
            elif row["event"] != "dependency":
                if row["code"] not in (200, 502):
                    reason = f"HTTP {row['code']} originated here"
                elif child is None or downstream:
                    if row["code"] == 502 and (not downstream or downstream["code"] == 200):
                        reason = "502 with no failing child"
                    elif row["ms"] - (downstream["ms"] if downstream else 0) > floor:
                        reason = "Delay exceeds child duration by more than the threshold"
                if not reason:
                    uncertain.append(f"{name} lacks local evidence")
            if reason:
                evidence.setdefault(name, {})[route] = reason
    ranking = rank(bad)
    roots = [x["service"] for x in ranking if x["service"] in evidence]
    if not roots and (bad or gaps or not paths):
        state = "abstained"
    elif not roots:
        state = "healthy"
    elif gaps or uncertain:
        state = "partial"
    else:
        state = "supported"
    return dict(state=state, roots=roots, evidence=evidence, gaps=gaps,
                uncertain=uncertain, ranking=ranking, traces=traces, routes=sorted(paths))
