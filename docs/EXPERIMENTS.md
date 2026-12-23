# Synthetic case study

Windows 11 build 26300, 12 logical CPUs, 7.69 GiB visible, Python 3.12.10, sklearn 1.10.0. Seeds 31, 42, 73. Each fits 48 isolation trees on 120 healthy requests and tests 60 new requests. Fixed weights, no validation tuning. Each seed has 20 clean, 20 partially missing and 20 noisy requests. Missing removes one shuffled span and all event tags. Noise adds 30 ms to one span. One third of requests have no injected fault. Faults sample config, pool, unavailable, timeout and latency. Ground truth is used for scoring only. Event tags explicitly distinguish local and propagated symptoms, making this simulation easier than opaque production logs.

| Method | First choice correct |
|---|---:|
| Severity | 41.7% |
| First finish | 42.5% |
| Graph | 82.5% |
| Log | 67.5% |
| Combined | 90.8% |

109/120 correct including abstentions as misses. Mean ranking time 44.69 microseconds. Removing graph evidence reduced accuracy to 79.2%. History was absent from offline runs. Removing timing had no effect. Top three gave no improvement as missing spans sometimes removed the root entirely. No generalization claim.

Statistical F1 0.922 with 30% false alarms. Isolation Forest and OR hybrid F1 0.803 with 98.3% false alarms. Timing differences between healthy training and evaluation plus artificial noise warrant investigation. Keep ML offline. See raw.jsonl for measurements and results.json for ablations.

performance.json records 200 direct requests, 200 monitored ticks and 30 state reads with allocation tracing. Means were 0.281, 3.123 and 10.111 ms respectively. These workloads differ in route mix and persistence. Peak traced Python allocations were 275474 bytes, excluding native memory. The five simultaneous config faults yielded four escalations while other faults remained and one resolution. This drill measures sequential approval execution, excluding human wait time.

## HTTP worker measurements

The first distributed smoke test failed due to network latency and timeout ordering. TCP_NODELAY and decreasing timeouts toward storage corrected the initial failures. A 60-request follow-up showed 62.54 ms p95, one spurious incident and two escalations in five recovery drills (docs/http_initial.json). The longest healthy request took 74.26 ms. We raised the HTTP floor from 25 to 100 ms and changed simulated delay from 35 to 150 ms per level. This trades sensitivity for fewer false alarms. It is specific to this lab. The original local mode is unchanged.

Afterward, 60 healthy ticks had a median of 31.41 ms and p95 of 61.92 ms, zero incidents and five successful recovery drills (http_benchmark.json). These are observed results, not guarantees. Run python measure_http.py on an idle machine.

## Chronological ML test

Run python calibrate.py with scikit-learn installed. Each run saves a new timestamped directory. The recorded run is experiments/1797946534402475000. Windows contain three requests with no shared trace IDs. Seeds 101, 202 and 303 produced 48 healthy training windows, 24 validation windows with config and latency faults, then 36 test windows with pool, timeout and unavailable faults. These are distinct injection names but share synthetic symptoms. The model uses max and mean gateway latency, error fraction, peak storage latency, dependency event count and span count. Zero fills absent latency. Trees use raw features. A fixed 64-tree forest used validation F1 to select a threshold of 0.623385 before test collection. FOREST_THRESHOLD overrides selection.

The forest caught 4/18 faults with 0/18 false alarms and F1 0.364. Statistical and OR hybrid methods both caught 18/18 with zero false alarms. The combined ranker placed the target first in 18/18. Batch scoring averaged 71 microseconds per window. This small clean synthetic set has strong local event signals. It does not demonstrate real-world accuracy. Keep ML offline. The earlier in-process experiment uses different units and workloads and cannot establish a before/after ML improvement.

## Simultaneous failure study

Run python -S multi_eval.py. The recorded run is multi_runs/1797946725934084700. cases.jsonl stores raw HTTP traces, seed, service pair and scenario labels. predictions.jsonl contains the per-condition predictions, evidence and timings. summary.json reports set-level and micro-averaged metrics. test_diagnosis.py replays the saved traces without invoking the workers.

Each of seeds 41, 72 and 103 covers all ten unordered service pairs. Two deterministic faults from config, pool, lock, unavailable and cascade are active together during an orders request and a users request. Five paired evidence conditions reuse each of the 30 captures. These are 150 variants, not 150 independent cases. Span removal samples positions per route. All conditions shuffle spans. The detector receives traces and route names without injection settings. The top-two comparator always takes up to two ranked candidates before evidence filtering.

| Evidence | Both correct | Top two | Micro F1 | Abstained |
|---|---:|---:|---:|---:|
| Complete | 30/30 | 30/30 | 1.000 | 0 |
| Event tags removed | 24/30 | 15/30 | 0.947 | 0 |
| One span removed per route | 16/30 | 16/30 | 0.868 | 0 |
| Two spans removed per route | 8/30 | 8/30 | 0.737 | 3 |
| Tags and one span removed per route | 10/30 | 10/30 | 0.788 | 1 |

Exact match requires the full set with no additional predictions. Abstentions count as misses. The 95% percentile ranges use 1000 bootstrap resamples of the ten service pairs, keeping seeds together. With tags removed the range is 60–100%. A perfect complete-data result yields a degenerate bootstrap interval. Small synthetic samples, known routing, direct local tags and simulated status codes limit generalization. No improvement in exact match was observed under span removal.

## Advisory detection under changing load

Run python -S drift_eval.py. The captured run drift_runs/1797946945106761400 contains samples.jsonl and summary.json. Five independent seeded streams each have 360 synthetic latency measurements, a gradually rising baseline, seven isolated spikes, four missing samples and three 18-sample delay episodes. Missing samples count as no signal, including five missing positives across the streams. All methods use past observations. The rolling 30-sample reference excludes failed, hard-limit and majority-vote outliers. Eight samples warm the adaptive limits. The exponentially weighted mean uses alpha 0.2. The static comparison uses 100 ms.

| Method | F1 | False positives | Episodes detected |
|---|---:|---:|---:|
| Static | 0.745 | 28 | 11/15 |
| Moving mean | 0.930 | 35 | 15/15 |
| Z score | 0.928 | 36 | 15/15 |
| Median deviation | 0.930 | 35 | 15/15 |
| Exponential mean | 0.930 | 35 | 15/15 |
| Sustained vote | 0.951 | 0 | 15/15 |

A sustained vote requires three of five rules twice consecutively, except errors and measurements above twice the floor alert immediately. It found 245 of 270 positive samples and waited one sample on average to flag an episode. The lower false-alarm count trades away sensitivity to short anomalies. The dataset was designed to exercise these rules. It is not an independent production validation. In live use the signal is displayed separately so that one method cannot authorize recovery.

## Release candidate audit runs

The preceding sections preserve the original 0.9.0 results. See CASE_STUDY.md for corrected measurements. The historical Isolation Forest result did not reproduce exactly. On rerun it labeled all 36 HTTP test windows anomalous, yielding 18 true positives and 18 false positives. The earlier model detected only four faults with zero false positives. Threshold fitting and timing features are sensitive to local load and these small samples.

Run python validation_suite.py with the optional ML dependencies for a fresh holdout. Use python multi_eval.py for the two-fault comparison. Both write timestamped directories. GET /evaluation/paired reads the most recent paired HTTP summary. The method codes A, D, T, L and H mean severity, caller propagation, finish time, observed log and historical evidence. Each four-letter combination omits the absent component. Raw timings in validation/http_current.json use the corrected generator. The captured v0.9.0 experiments are retained for comparison.

## Route-specific graph ranking replay

Run `python graph_eval.py validation/1797948056423033100/windows.jsonl`. The replay uses the original held-out fault windows and their same four telemetry variants. Candidate features use observed spans and known route topology. Ground truth is read only to count first-choice hits. The replay is exploratory because the archived test set was available during development.

| Condition | Published baseline | Full candidate | Without propagation | Without local evidence |
|---|---:|---:|---:|---:|
| Clean | 36/36 | 36/36 | 36/36 | 36/36 |
| Noise | 35/36 | 32/36 | 36/36 | 32/36 |
| Missing spans | 31/36 | 28/36 | 31/36 | 27/36 |
| No event tags | 36/36 | 36/36 | 36/36 | 36/36 |

Candidate ablations hold preparation fixed. The published reference also differs in history use and span aggregation. Within the candidate, the propagation feature reduced noise and missing-span accuracy. Retain the deployed ranker pending fresh held-out results. Counts are preserved in graph-replay.txt.

## Recorded CPU model comparison

The model comparison panel uses the raw CPU artifact from GitHub Actions run 51313578239. The registry returns the source run, artifact ID, seed list and SHA-256 of the recorded JSON. Training uses healthy windows, calibration uses validation windows, and test windows are disjoint. These are synthetic experiments, and the autoencoder never changes the active detector.

| Telemetry | CPU autoencoder | Isolation Forest | Statistical |
|---|---:|---:|---:|
| Clean | 0.9697 | 0.6642 | 1.0000 |
| Noisy | 0.6944 | 0.6340 | 0.6667 |
| Missing spans | 0.9552 | 0.6081 | 0.9855 |
| No event tags | 0.9697 | 0.6642 | 1.0000 |

Values are mean F1 across three seed splits. Noise favored the autoencoder in this artifact. Clean and missing-span windows favored the statistical detector. Reported drift reflects changes in observations and needs labels to establish performance degradation.
