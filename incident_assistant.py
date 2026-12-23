"""Deterministic, read-only retrieval against a selected incident."""
import re

TOPICS = {
    "diagnosis": {"cause", "diagnosis", "root", "why", "evidence"},
    "recovery": {"recovery", "recover", "verification", "verified", "probes"},
}


def answer(incident, question):
    words = set(re.findall(r"[a-z]+", question.lower()))
    topics = [topic for topic, terms in TOPICS.items() if words & terms]
    cited = f"/incidents/{incident['id']}"
    if len(question) <= 160 and len(topics) == 1:
        topic = topics[0]
        if topic == "diagnosis":
            info = incident.get("diagnosis") or {}
            evidence = info.get("evidence") or {}
            roots = [name for name in info.get("roots", []) if evidence.get(name)]
            if roots:
                return dict(status="supported", topic=topic, services=roots,
                            evidence={name: evidence[name] for name in roots},
                            citations=[cited + "#diagnosis"])
        elif "after" in incident:
            return dict(status="supported", topic=topic, state=incident["state"],
                        method=incident.get("verification"),
                        spans=[{key: span[key] for key in ("service", "trace", "code")}
                               for span in incident["after"]],
                        citations=[cited + "#after", cited + "#state"])
    return dict(status="abstained", citations=[],
                reason="Select a single topic with recorded diagnosis or verification evidence.")
