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

## Platform preview baseline, December 23

Reviewed the stable source, local snapshot history and public main. Local unittest reported 32 passes and two optional skips. See REQUIREMENTS_MATRIX.md for the remaining scope. Work is staged on dev/platform-preview. Next action: verify the shared API and worker entry points, then package a loopback-only Docker deployment and smoke-test it where Docker is available.

Docker image and isolated Ubuntu runtime smoke job added. Local Docker CLI exists but its Desktop Linux engine pipe denies access. Container CI has not run on this branch. Existing application bindings are unchanged.

Graph replay and ablations completed on 36 archived held-out faults per condition. Propagation hurt noisy and missing telemetry. Existing diagnosis retained. Next milestone is independent recovery verification and failure-path tests.

The HTTP recovery verifier now runs outside the controller process. The local assistant supports structured incident diagnosis and verification citations. Nine recovery and diagnosis tests and eight deterministic assistant fixtures passed. PyTorch is unavailable in the local environments. The candidate graph ranker remains offline. Docker Desktop refused local daemon access, so the container job is the remote validation path.

Consolidated local verification: 37 tests discovered, 36 passed with FastAPI and one OpenTelemetry SDK skip. Selected-module line coverage was 963/1220 (78.9%), excluding the verifier child process. The assistant fixture replay passed all eight cases. GitHub automatic approval review rejected upload of the preview source because it did not recognize publication approval in the attached specification. No preview PR, hosted CI run, merge, Pages change or prerelease was created. Resume at the reviewed local tip after direct chat approval for the GitHub upload.

Added a versioned model inventory endpoint and CPU autoencoder evaluator with matched held-out comparisons. PyTorch is absent locally. The fresh capture execution was blocked by automatic review, which flagged an unexpected external connection. Do not count that capture as verified. The hosted jobs are the remaining verification path.

## v1.1.0 publication verification

Main 1beae16 passed all seven jobs in GitHub Actions run 51313578239. The existing release ZIP matched its SHA-256 sidecar. CPU artifact 17653203326 was inspected without rerunning evaluation. Mean F1 across seed splits, in autoencoder / Isolation Forest / statistical order: clean 0.9697 / 0.6642 / 1.0000, noise 0.6944 / 0.6340 / 0.6667, missing spans 0.9552 / 0.6081 / 0.9855, and no event tags 0.9697 / 0.6642 / 1.0000. The signed-in GitHub release form disconnected during file attachment. Publication and download verification remain pending.

Flagship finalization adds strict imported span reference validation, sample-gated latency percentiles, full healthy trace checks in the recovery verifier, and a dashboard model comparison tied to the preserved CPU artifact. The release job on main uses the tested archive, waits for the matrix and experiment jobs, and verifies the downloaded checksum after publishing.

## Stable v1.1.0 published

Main 089d81399b83396ce1b4cdfe85dd4324f3b35d53 passed the seven validation jobs and the separate publication job in run 51392814594. GitHub created the stable tag at that commit and downloaded the published ZIP and checksum successfully. The ZIP contains 98 members. SHA-256: cf5bf40e022c559f9f63e483630da8095ec3380b3a2496e142d77f6509409201. The Windows smoke test extracted that archive and reached the dashboard, /shop/orders and /models. Local coverage was 970/1228 selected executable lines, 38 tests passed, and one SDK test skipped. The public recorded demo showed the deployed topology and model comparison.

## Workspace redesign

The previous mobile navigation wrapped the Recovery tab onto a second row. The Overview displayed a p95 before enough samples had accumulated, and the Signals percentile heading lacked a corresponding data cell. The redesigned shell keeps all five entries visible on phones, gives each view its own heading, uses scoped table headers and bounded scroll regions, and avoids refreshing focused workspace controls. Incident investigation can retrieve cited evidence without leaving the page. The recorded explorer shares the same dark neutral palette and remains read-only.

The existing Edge desktop and 390-pixel browser workflows passed with navigation and table semantics assertions. Existing experimental artifacts were reused. Offline training workflows can still run explicitly from Actions.

## Investigation workbench

Reorganized the Overview around the live dependency graph and service inspector. Added a sample-window latency chart, a trace waterfall, incident severity filters, experiment views, a separate recovery approval and verification layout, and persistent theme and navigation controls. Browser screenshots and Cloudflare build preparation are documented in WORKBENCH.md and PAGES.md. Historical releases and deployed URLs are unchanged.
