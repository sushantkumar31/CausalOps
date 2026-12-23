# Investigation workbench

## Design review

The previous interface led the Overview with summary cards and put investigation evidence in separate areas. Experiments started with a long stack of similarly weighted tables. The workbench now puts the service graph beside the selected service's metrics, draws direction from the API dependency map, and distinguishes observed dependency failures from other failed requests. The gap between graph edges and their nodes was corrected after the first screenshot review.

Signals plots individual observations in timestamp order with an explicit latency floor. The trace inspector derives positions from recorded span end times and durations. Missing spans do not appear as fabricated bars. The experiment filters expose detector comparisons, workload drift and simultaneous faults without duplicating the existing experiment data. Recovery separates proposed approvals, verifier evidence and the audit ledger. Only the Overview shows injection controls.

The design uses a neutral warm surface, an amber selection accent, monospace measurements and a shared border treatment. Light and dark preference and compact desktop navigation persist locally. The command menu opens with Ctrl+K or Command+K and navigates only. The design retains the original Python entry point and frontend dependency footprint.

## Validation scope

- Before-and-after captures and additional viewport captures are in the workspace's ui-review directory.
- Representative palette checks against the panel surface returned 14.20:1 for primary dark-theme text and 8.24:1 for muted dark-theme text. The light equivalents were 14.81:1 and 7.26:1.
- The dashboard HTML increased from 22,479 bytes to about 32.6 KB. No runtime load or frame-rate improvement was established.
- The existing application API and experiment artifacts are used as-is. Approval expiry is enforced by the controller, which exposes no countdown timestamp to this interface.
- The local Docker CLI could not access its daemon. Hosted verification requires publishing the branch. A full assistive-technology audit has not been completed.
- The Cloudflare static build is prepared. The GitHub Pages demo stays current until account authorization, publication approval and a verified Cloudflare deployment are available.

## Verification record

The full local suite reported 38 passes and one optional SDK skip. Edge passed the incident, citation, recovery, navigation, theme and chart checks at 1920×1080, 1440×900, 1366×768, 1024×768, 820×1180, 390×844 and 360×800. Additional captures cover Overview, Incidents, Signals and Recovery in light mode. The empty-state harness now collects actual startup spans without generating an incident before the workflow begins, so a slow cold-start sample cannot consume the fixture's empty state. The isolated Pages build produced only index.html and _headers.

## Runtime sample

A Windows process-tree smoke benchmark used an in-memory database and the real five HTTP workers. The server answered its first health probe in 1.094 s. An eight-second idle sample used 0.0625 controller CPU seconds, compared with 0.0938 during 32 state requests at four polls per second. State responses had 5.151 ms median and 25.457 ms p95 latency, with a median body of 28,083 bytes. Observed working sets were 25.97 MiB for the controller and 156.76 MiB summed across the controller and five worker processes while polling. The sum may count shared pages multiple times. These are short local measurements, not a load test or a browser render benchmark.
