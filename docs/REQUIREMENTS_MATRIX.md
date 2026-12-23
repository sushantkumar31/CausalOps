# Platform preview requirements

Baseline: public v1.0.0, commit a04ad27. Local staging history uses a separate snapshot. Existing release and raw experiments are the baseline for this development phase.

| Requirement | Existing implementation | Missing work | Status | Verification evidence |
|---|---|---|---|---|
| Distributed lab, telemetry and bounded faults | Five HTTP workers, correlated spans, optional SDK, controlled injection | Assess more scenarios and realistic concurrent load | Baseline verified | test_services.py, test_integrations.py, run 51136267225 |
| Statistical and classical ML | Active statistical rules and offline Isolation Forest | Model registry, drift reporting and broader workload evaluation | Partial | docs/CASE_STUDY.md, validation_suite.py |
| CPU deep learning | No trained model in release | Evaluate a small CPU model against the matched held-out baseline | Open | No DL metrics reported |
| Graph diagnosis, explanations and overlapping failures | Evidence-ranked candidates, pair evaluation, recorded viewer | Evaluate signature discrimination, abstention and unrelated incidents | Partial | diagnosis.py, test_diagnosis.py, docs/CASE_STUDY.md |
| Incidents and safe recovery | SQLite audit history, approval, stale checks, target and gateway probes | Evaluate a verifier outside the controller process | Partial | docs/SECURITY.md, test_lab.py |
| Evidence-grounded assistant and retrieval evaluation | Evidence is already available through diagnosis and incident APIs | Read-only citation and abstention interface, retrieval benchmark | Open | No assistant metrics reported |
| API and persistence | Standard-library server and optional FastAPI share the contract. SQLite is the local store | Evaluate migration and PostgreSQL needs before adding dependencies | Partial | docs/openapi.json, test_integrations.py |
| Dashboard and static demo | Live local UI and read-only recorded public demo | Verify future UI changes and add panels alongside implemented capabilities | Baseline verified | docs/browser-test.txt, docs/mobile-test.txt |
| Deployment and CI | Source ZIP and hosted OS/Python matrix | Docker configuration and runtime smoke test | Partial | release.py, run 51136267225 |
| Performance and portfolio | Resource measurements, case study and four evidence-backed bullets | Profile changed paths before proposing native optimization | Partial | performance.json, docs/AUDIT.md |

Local baseline recheck on December 23, 2026: 34 discovered, 32 passed and both optional integration tests skipped in the default environment. Stable hosted CI previously passed with the integrations installed.

Docker configuration and CI smoke test are staged. Runtime verification remains pending because the local Docker engine denies access.

Route-specific propagation candidate evaluated in graph_eval.py. Regression under noise and missing spans is documented in EXPERIMENTS.md. Fresh held-out evaluation and recovery verification remain open.

HTTP subprocess verification and the deterministic incident assistant are implemented. Local focused tests cover successful recovery, timeout, duplicate approval, citation references and unsupported inputs. Similar-incident retrieval, CPU deep learning and model registry remain open.
