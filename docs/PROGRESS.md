# December 22, 2026

Verified — environment, project spec, in-process demo, manual dashboard capture in Edge and local evaluation.
Tested — 9 passing tests including HTTP recovery, expiry, restart, concurrency of faults and stale actions. Reports in tests.txt and ../performance.json.
Implemented — CI workflow, documentation and optional evaluation.
In progress — acceptance audit. See KNOWN_ISSUES.md.
Blocked — git init denied on .git, external dependency installation unavailable. No publishing.
Planned — add independent service boundaries and trace ingestion first, then validation and calibration on disjoint scenarios. Suggested commit when writable: Build local CausalOps lab with verified recovery and seeded evaluation.

## Distributed milestone, December 22

Verified — five HTTP worker processes with correlated trace IDs, independent storage and two routes. Protected read-only import and inspection, aggregate metrics, probe-based recovery, failure escalation, Edge capture and chronological calibration completed. Tests ran against disposable databases. No changes made to the existing lab.db by these tests.
Tested — 14/14 passed in the clean virtual environment. Line tracing in docs/tests.txt excludes child execution. See docs/EXPERIMENTS.md for both failed and successful measurements. Statistical detection remains active. ML remains offline.
In progress — full release audit. Blocked — Git metadata and package acquisition as previously recorded. Planned next — multi-root evaluation with independent concurrent incidents, missing spans and uncertainty analysis. Suggested commit when writable — Separate HTTP workers and validate trace ingestion and held-out detection.

## Multiple causes milestone, December 22

Verified — Edge screenshot docs/dashboard-multiple.png shows two active faults on separate routes. GET /diagnosis, incident snapshots, separate approvals and GET /evaluation/multiple implemented. Measured 30 paired HTTP cases and 150 evidence variants. Release remains pending.
Tested — 22/22 clean-environment tests passed. Replay checks all 150 predictions against raw data and regenerates metrics. See docs/tests.txt and docs/EXPERIMENTS.md. No publishing.
Planned — benchmark statistical detectors on changing workloads and add sustained alert and drift handling. Blocked — existing Git metadata and package acquisition limitations. Suggested commit when writable — Diagnose concurrent service failures and quantify missing evidence.

## Local release candidate 0.9.0

Implemented — bounded detectors and signals, drift evaluation, memory and CPU measurements, worker contention drills, registration, pagination, OpenAPI, manual pause, audit history, recorded explorer, browser verification, release packaging and CI matrix.
Tested — 29 tests passed in the project and clean extraction. Edge callback confirmed the disposable recovery workflow. Recorded experiment and release documentation updated.
Verified — local package only. See docs/RELEASE.md and docs/AUDIT.md for scope. Suggested commit when Git metadata is writable — Package CausalOps reliability lab with tested operations and recorded experiments.
Blocked — external dependencies and Git metadata access as previously recorded. Planned before v1 — resolve the stack gaps in KNOWN_ISSUES.md, run remote CI and review license and publication authorization. No stable release or external publication performed.

## Audit and 1.0.0 candidate

Verified the original archive checksum, reran the baseline and stored raw reproduction, corrected event attribution and recovery preflight, tested the optional FastAPI transport, added SDK instrumentation and conditional tests. Ran a fresh matched HTTP comparison and two-fault evaluation. See CASE_STUDY.md for the revised negative and positive findings. Desktop and mobile Edge checks passed. Local FastAPI suite passed 33 with the SDK test skipped. Git history resides in release-source. Origin is the private repository sushantkumar31/CausalOps. License and stable tags are intentionally pending approval.

## Private CI

All four jobs passed on Ubuntu and Windows with Python 3.11 and 3.12 in [GitHub Actions run 51133284012](https://github.com/sushantkumar31/CausalOps/actions/runs/51133284012) at b10623e. The Ubuntu 3.12 log confirms all 34 tests passed with FastAPI and OpenTelemetry installed. Both Windows jobs also passed desktop and mobile browser checks.

## 1.0.0

Approved MIT licensing, stable tagging and public distribution. Five jobs passed in [run 51133952065](https://github.com/sushantkumar31/CausalOps/actions/runs/51133952065). Only recorded telemetry belongs on the public site.
