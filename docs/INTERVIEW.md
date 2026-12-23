# CausalOps interview guide

- **Architecture.** A loopback controller drives five HTTP workers. Correlated spans describe the request path. The controller validates telemetry and stores bounded event and incident histories in SQLite.
- **Detection and diagnosis.** Statistical signals identify anomalous windows. The dependency graph and local evidence rank hypotheses. Simultaneous faults can weaken this evidence, and the system can abstain when spans are missing.
- **Offline evaluation.** Isolation Forest and the CPU autoencoder use disjoint training, calibration and test traces. The autoencoder improved F1 on noisy windows in one archived comparison. Statistical detection scored better on clean and missing-span windows.
- **Recovery.** Approval permits one bounded simulator action. A separate process probes the affected worker and gateway routes. Failed, partial or timed-out verification escalates the incident.
- **Scaling limits.** This is a local lab with synthetic workloads. A multi-host design would need durable telemetry delivery, operator identities, shared state and verification from a separate trust boundary.

## Resume bullets

- Built a five-service HTTP reliability lab with correlated traces, bounded SQLite histories, and a browser dashboard.
- Compared three CPU-compatible anomaly detectors across four telemetry conditions using three disjoint seeded splits.
- Evaluated graph diagnosis on 36 held-out injected-fault windows per condition and documented where missing spans and noise reduced first-choice accuracy.
- Implemented approval-gated recovery with a separate HTTP verifier and tested success, timeouts and duplicate approvals.
