# Local API and safety

Use one serialized HTTP server on 127.0.0.1:8765 and a background thread. Constrained available RAM and unavailable pip packages motivated standard-library HTTP, direct SQLite and a small cycle-safe reverse traversal. Span retention trims to 5000 every 100 ticks. Incident records persist. SQLite reads stock from the demo products table.

GET /health returns server status. /health/{service} runs a probe. /shop/orders and /shop/users run demo requests. /graph lists dependencies. /state returns graph, fault names, active targets, last 150 spans and latest 30 incidents. /incidents returns up to 50 incidents including timeline, ranking and verification. /logs and /traces expose the latest 150 spans. /metrics aggregates the same window by service. /traces/{id} retrieves retained live spans. /evaluation/http returns the latest HTTP benchmark summary. /evaluation returns stored results.

POST /inject accepts {"service":"inventory","fault":"latency","level":2,"duration":60}. Level 1–3, duration 1–120 seconds. POST /recover accepts {"id":"incident ID"} for preview. Only explicit boolean approve=true executes. Both require the page's X-Lab session value and a JSON body up to 1024 bytes. Invalid requests return 400, denied 403, unknown routes 404 and oversize bodies 413.

One action removes a matching in-memory injection. No command interpreter, process control or external target. One attempt per incident with five seconds between actions per service. Expiry is processed on ticks. A restart escalates stale pending incidents. Local and gateway probes gate resolution. Escalation requires manual investigation. No automatic retries. A local process can fetch the page token. Use only on a trusted machine and never proxy or expose the server.

## HTTP worker boundary

The controller starts a fresh worker for each service on an OS-assigned loopback port, distributes a per-run credential through private pipes and shuts workers down with the controller. Calls pass traceparent headers. The first synthetic parent is removed when importing the chain. The storage worker owns a disposable SQLite catalog. The controller persists spans and incidents in LAB_DB. Transport errors become 503 observations. A missing worker cannot be repaired through the fault toggle. The controller escalates those observations. Closed incidents beyond the latest 1000 are pruned.

POST /ingest requires X-Lab and accepts up to 8192 bytes containing a JSON array in the same format as GET /traces/{id}. Each batch describes one path with at most five spans. Parent links determine order. Exact replays return 200, new batches 201 and conflicting or malformed batches 400. GET /imports/{id} reads one of the last 500 batches. Imported data is ranked separately and cannot authorize recovery or change the live baseline.

## Cross-route analysis

GET /diagnosis and the diagnosis property of GET /state contain the latest observed users and orders paths, limited to one trace per route within 20 seconds. Each new incident stores a snapshot. The live view clears its sample after an approved action. Requests are sequential, so the displayed paths need not represent the same instant.

diagnosis.py groups evidence by service, deduplicating shared dependencies. A local event supports a candidate. Without event tags, the demo protocol propagates child errors as 502. Other errors, a 502 without a failing child, or substantial elapsed time beyond the child can support a local source. The score orders candidates. The evidence filter selects a variable number of causes. A transport error does not prove a worker failed. Missing observations are recorded as gaps. No supported source with incomplete or anomalous data yields abstention. Partial means at least one source has support with gaps or unresolved symptoms. Healthy refers only to observed paths. These states are qualitative, not probability estimates.

Missing-only cases escalate. A recovery proposal requires a supported service, an observed nonzero status and a matching registered injection. No group action exists. GET /evaluation/multiple reads the latest completed multi_runs summary.

## Operator API additions

GET /openapi.json serves the route specification. GET /services returns dependencies, last status, resident bytes, recent aggregates and monitor values. POST /services accepts {"service":"orders"} to refresh an existing demo identity. No caller-defined address is accepted. GET /prometheus exposes recent window values as gauges. GET /anomalies and /audit list sustained signal transitions and action records. Those lists and /incidents accept limit from 1 to 100 and offset from 0 to 1000. GET /incidents/{id} returns stored evidence, diagnosis, approval progression and any verification observations. GET /evaluation/drift loads the most recent drift study. GET /recorded serves the offline explorer.

POST /control accepts {"paused":true} or {"paused":false}. A pause blocks new executions while leaving the preview available through the API. It resets on restart. The same X-Lab header is required for all writes. A preflight expiry or transport failure escalates without removing the fault. A ten-second verification budget and per-hop deadlines bound checks. Gateway and storage actions probe both routes. Audit and signal history each retain 1000 entries. Storage write failures pause the controller. No remote target, shell command or arbitrary resource identifier is accepted.

Monitor settings default to 30 observations, alpha 0.2 and two consecutive votes. They can be changed through the Monitor constructor. On a single host CPU and memory are per-process measurements. Endpoint summaries are rolling gauges. The synthetic HTTP lab is deliberately serial, so the measured timings are not load capacity estimates.

## Candidate architecture

Both app.py and asgi.py use the same runtime context, lab lock, fixed service graph and Handler contract. The Uvicorn adapter runs shared synchronous operations in a thread pool, rejects non-loopback peers and duplicate sensitive headers and bounds streamed request sizes. For the optional SDK, set LAB_OTEL=1 before creating workers. Tracing is disabled by default. The local exporter keeps a bounded per-process buffer and no external endpoint is configured.

The revised event classifier takes only status, elapsed time, immediate children and the latency floor. It does not read the injected kind, expected service or trial labels. Registration and generation lookup are recovery policy checks. The extra preflight requires a continuing local symptom before changing an injection.
