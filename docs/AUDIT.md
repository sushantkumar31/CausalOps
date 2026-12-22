# Engineering audit · 1.0.0 candidate

## Decision

Proceed with private verification only. No stable tag, public deployment or project license has been applied. Native Git could not write metadata in the original workspace root. A dedicated release-source repository was initialized from the SHA-256-verified 0.9.0 archive. The import commit describes when the snapshot was imported, without backdating.

## Implementation review

Reviewed application handlers, data storage, worker lifecycle, trace validation, scoring and policy boundaries, dashboard rendering, test harnesses, experiment generators and release tooling. The archive checksum matched ba6b1b68d55806688e103defb3f81ea4b30d8f4e433805f155f3e9d5045aee80. Baseline tests passed 29/29. Reruns preserved the original files. The audit identified injection-derived local evidence, an uninformative historical ablation when history was absent, and a preflight which could clear a currently healthy intermittent target. See CASE_STUDY.md for methodology and contrary results.

The FastAPI adapter runs the shared HTTP contract via Uvicorn. Local tests used FastAPI 0.115.12 and Uvicorn 0.34.0 installed in a new environment from cached wheels. The SDK path uses a separate tracer provider per worker, extracts the incoming traceparent, forwards the active span ID and retains up to 64 completed spans locally. The SDK dependency was unavailable in the offline workspace. All four jobs passed on Ubuntu and Windows with Python 3.11 and 3.12 in [GitHub Actions run 51133284012](https://github.com/sushantkumar31/CausalOps/actions/runs/51133284012) at b10623e. The Ubuntu 3.12 log confirms all 34 tests passed with FastAPI and OpenTelemetry installed. Both Windows jobs also passed desktop and mobile browser checks.

## Windows evidence

- Python 3.12.10, 34 discovered, 33 passed and one skipped in the FastAPI environment. The skipped test requires opentelemetry-sdk. See tests.txt. The standard-library check skips the two integration extras.
- Line tracing recorded 931 of 1174 executable lines (79.3%) across eleven modules. This includes the new tracing and paired-study modules. It is not branch coverage. Child processes are not traced. The storage worker is additionally exercised on a thread.
- The corrected HTTP timing drill returned a median 42.48 ms and p95 63.65 ms across 60 healthy ticks with no incident. Five single-fault recovery drills resolved. The isolated old concurrent drill escalated four of five attempts. These are synthetic, serialized local measurements.
- Desktop and 390-pixel Edge tests exercised service selection, injection, incident search and filtering, trace view, cancellation, pause and resume, preview, approval, signal and experiment views, empty and disconnected states. Export initiation was checked with a test link hook. The tests do not verify OS download completion or every possible browser and screen reader. Mobile inspection corrected viewport clipping in the original capture.
- The release builder checks archive integrity, selected credential patterns, source compilation, tests without site packages and script syntax. These checks cannot guarantee that every possible secret would be detected.

## Verified resume bullets

- Implemented five loopback HTTP workers with trace correlation, SQLite incident history and a FastAPI control interface.
- Evaluated statistical detection and Isolation Forest on 432 distinct synthetic request traces across three seeded runs and separate training, validation and test windows.
- Audited injection-derived evidence and compared two-fault diagnosis against a top-two baseline on 30 paired trials under five telemetry conditions.
- Built approval-gated recovery with stale-action rejection, direct and gateway probes, audit history and desktop and mobile browser checks.
