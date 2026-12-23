# CausalOps | Local reliability lab

Investigate cascading failures in a simulated commerce application. Compare probable causes, review the supporting spans and approve a narrowly scoped recovery. This 1.3.0 release uses Python, SQLite, SVG and browser JavaScript. Optional evaluation uses scikit-learn.

![Service graph and selected-service signals in the workbench](docs/investigation-workbench.png)

## Run locally

Download the [recommended stable v1.3.0 ZIP](https://github.com/sushantkumar31/CausalOps/releases/download/v1.3.0/CausalOps-1.3.0.zip), extract it into a writable directory and open a terminal there. Use CPython 3.12 with SQLite. The dashboard and tests need no third-party packages.

```powershell
python app.py
```

On Linux run python3 app.py from the project directory. Open http://127.0.0.1:8765 using that exact address. Select inventory and latency, run the scenario, then inspect orders and gateway. Preview recovery and approve within 60 seconds. Open Incidents to inspect the recorded probes. Use Ctrl+C to stop. To start fresh without deleting history, set $env:LAB_DB='new-run.db' in PowerShell before starting. Use ':memory:' for disposable runs. RATE defaults to 2 and is clamped to 0.2–5 requests/s before processing time. Set SPIKES=1 to enable bursts and SEED to control intermittent faults.

## Explore a recorded demo

Try the [read-only demo](https://sushantkumar31.github.io/CausalOps/) or open [recorded.html](docs/recorded.html) in a browser without starting Python. Select a service pair and remove spans or event labels. Compare the predicted services with the injected pair. This page contains recorded data and cannot change a running lab.

## Operations

- Signals shows moving averages, working sets and recent alert changes. The sustained detector is advisory. Incidents still use the established error and median deviation rule.
- Recovery lets you pause new approvals, review individual actions and inspect the audit trail. An expired fault escalates for review. Pause applies to the current process.
- Experiments compares the synthetic benchmarks and exports the displayed summaries as JSON. [Release notes](docs/RELEASE.md) describe the captured results.
- [OpenAPI](docs/openapi.json) lists the HTTP routes. Use [the operating notes](docs/DECISIONS.md) for limits and approval policy.

## Architecture

```mermaid
flowchart TD
  Gateway --> Users
  Gateway --> Orders
  Orders --> Inventory
  Inventory --> SQLite
  Users --> SQLite
```

```mermaid
flowchart TD
  Requests --> Spans
  Spans --> Detector
  Detector --> Ranking
  Ranking --> Incidents
  Incidents --> Dashboard
  Dashboard --> Approval
  Approval --> Verification
  Verification --> Incidents
```

services.py starts five independent loopback HTTP processes by default. Set LAB_MODE=local for the original single-process simulator. telemetry.py validates span relationships and engine.py manages incidents and recovery. Click a trace ID to see worker IDs and timings. app.py serves index.html and runs the workload. The detector flags errors or latency above the larger of the mode floor (100 ms HTTP, 25 ms local) and the rolling median plus six scaled median absolute deviations. Ranking averages severity, affected caller fraction, earliest finish, local evidence and previous resolution with weights 3, 3, 1, 4 and 1. Missing evidence drops out of the denominator. Scores are heuristic. The proposed action targets a locally anomalous component and requires a matching active fault instance.

## Reproduction

- python -S check.py discovers 34 tests (optional integrations skip when unavailable) and saves docs/tests.txt with Python trace line counts.
- python measure_http.py compares HTTP and local modes. python benchmark.py runs local timings and a concurrent fault drill.
- python drift_eval.py records a new five-seed workload study. python build_demo.py regenerates the static demo and OpenAPI file.
- python browser_check.py runs the isolated Windows Edge recovery workflow. python release.py builds and rechecks a source ZIP using Python and Node.js.
- python capture.py regenerates the screenshot on Windows with Edge.
- For optional ML evaluation, create a virtual environment with python -m venv .venv, activate it, then run python -m pip install -r requirements.txt and python evaluate.py. Run python calibrate.py for the separate chronological HTTP experiment. Archive results.json and raw.jsonl before rerunning to preserve prior measurements.

## Audit results

On 72 held-out HTTP windows, the statistical rule scored 1.000 F1 with complete observations and 0.667 after adding latency noise. Isolation Forest scored 0.667 and 0.634 respectively. It remains an offline comparison.

In 30 paired two-fault cases the evidence filter recovered both causes 24 times, compared with 26 for the top-two baseline. With event tags removed it scored 24 versus 15. The event classifier uses measured response status, dependency responses and elapsed time. The earlier simulation assigned local event tags at injection time. Historical results in the archive use that earlier convention.

Run python validation_suite.py with the evaluation dependencies to repeat the paired comparison. Run python multi_eval.py to repeat simultaneous-fault experiments. See [case study](docs/CASE_STUDY.md), [measurements](docs/EXPERIMENTS.md), [audit](docs/AUDIT.md) and [limits](docs/KNOWN_ISSUES.md).

## FastAPI and tracing

For the FastAPI entry point use a fresh environment. On Windows run the following in the extracted directory.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.venv\Scripts\python.exe asgi.py
```

Use one server at a time. Both entry points use the same address, storage and recovery policy. Stop with Ctrl+C. On Linux substitute .venv/bin/python. For optional SDK spans install requirements-tracing.txt, set LAB_OTEL=1 in the environment and use HTTP mode. Run python -m unittest -v test_integrations with both extras installed. The bounded in-process SDK exporter sends nothing off the host.

## Navigation

- [Mobile screenshot](docs/mobile.png) and [desktop experiment view](docs/experiments.png)
- [Architecture and operator API](docs/DECISIONS.md) and [security](docs/SECURITY.md)
- [Recorded demo](docs/recorded.html) and [release notes](docs/RELEASE.md)

Contributions should preserve loopback binding, add regression tests and retain raw measurements. Released under the [MIT License](LICENSE).

## Docker

Use Docker Engine on Linux, or Docker Desktop with host networking already enabled. The app and workers retain their loopback bindings. Use a trusted workstation and keep port 8765 free before starting.

```powershell
docker build -t causalops:preview .
docker run --rm --init --name causalops --network host --cap-drop ALL --security-opt no-new-privileges --mount type=volume,src=causalops-data,dst=/data causalops:preview
```

Open http://127.0.0.1:8765. From another terminal, check service health with `docker inspect --format '{{.State.Health.Status}}' causalops` and stop it with `docker stop causalops`. The named volume persists across runs. The publish-free smoke test in CI uses an isolated network namespace and probes the running app through `docker exec`.

## Development preview

HTTP recovery sends fresh requests through a short-lived verifier subprocess. The verifier checks the affected worker and gateway routes with the remaining fault state and returns correlated spans. Failure, missing output and timeout escalate the incident. Simulation mode retains in-process verification.

The local read-only assistant accepts one bounded diagnosis or verification question at `/assistant/{id}?q=verification`. Responses cite fields of the selected incident. It uses deterministic retrieval and abstains when a single answer is unsupported. The Recovery view can open the recorded evidence. Docker verification is defined in CI.

## Investigation workbench

The local workbench uses the existing `python app.py` startup. See [design and verification notes](docs/WORKBENCH.md) and [public demo deployment](docs/PAGES.md). The public deployment output contains the recorded explorer only.
