# When a local error label makes diagnosis look easier

A storage failure can trigger errors in inventory, orders and the gateway. In the first simulator the component receiving an injection also assigned itself a local error label. The ranker never received a scenario ID directly, but its high-weight log feature and the evidence filter benefited from a signal that effectively identified the injected service.

The audit reran the archived 0.9.0 experiment from an isolated extraction. It reproduced 109 correct first choices from 120 single-fault trials and 30/30 complete two-fault trials. Those measurements describe the old generator. They do not establish accuracy on independent software.

## Intervention

The current worker infers the event from HTTP status, measured duration and observed child responses. A 502 with a failing child is treated as propagation unless independent local delay is visible. An outage producing a 502 at the same time as a failing dependency can now be ambiguous. The policy reads a registered fault generation only after diagnosis to decide whether removing that specific injection is allowed.

## Matched comparison

Three seeded runs used 32 healthy training windows, 16 validation windows and 24 later test windows per seed. Each window has two requests. None of the 432 trace IDs repeats. Validation uses config and latency. Test names are lock, unavailable, timeout, CPU, pool and cascade. Different scenarios can share symptoms. The two gap settings, zero and 50 ms, change pacing on one serial controller. They are not a concurrency stress test.

Each detector sees the same observed window. Statistical rules operate on individual spans and Isolation Forest uses window aggregates. Only validation labels select the forest threshold. The history feature here uses frequencies of earlier validation predictions, not test labels. The online implementation uses resolved incidents. Clean, noisy, missing and no-event variants reuse the same 72 holdout windows. The noise variant adds 110 ms to one observed span per request. Missing removes one per request. Shuffling reduces fixed traversal-order advantages in ties.

| Condition | Statistical F1 | Forest F1 | Combined first choice | Range over seeds |
|---|---:|---:|---:|---:|
| Clean | 1.000 | 0.667 | 36/36 | 100–100% |
| Latency noise | 0.667 | 0.634 | 35/36 | 91.7–100% |
| Missing spans | 0.986 | 0.609 | 31/36 | 83.3–91.7% |
| No event labels | 1.000 | 0.667 | 36/36 | 100–100% |

The ranges describe three seeds, not confidence intervals. The log-only baseline outperformed the combination on noisy observations. Removing log evidence dropped noisy first-choice accuracy to 50%. Removing the graph dropped first-choice accuracy without event tags to 69.4%. The timing feature is earliest observed completion, which may favor deeper calls. Missing causes count as misses. Removing all usable evidence makes the corresponding method abstain.

## Multiple failures

The corrected run used ten pairs and three seeds. Exact match fell to 24/30 on complete data, with a pair-bootstrap interval of 60–100%. The simple top-two baseline obtained 26/30. Removing event tags produced 24/30 versus 15/30. After removing two spans per path, the evidence filter found both causes in 7/30 and abstained five times. It can identify fewer than two services. The comparator has the advantage of knowing that two targets exist.

## Decision

Keep the statistical incident trigger. Keep the forest offline and the sustained monitor advisory. The output identifies plausible causes, not causal proof. Real production logs, asynchronous calls, clock skew and workloads outside the lab remain unvalidated.

Raw inputs and per-method ablations are under validation/1797948056423033100. The updated paired-fault run is under multi_runs/1797948080522166800. The earlier reproduction is under validation/reproduction.

## Independent hosted repeat

[Ubuntu run 51133952065](https://github.com/sushantkumar31/CausalOps/actions/runs/51133952065) reproduced statistical F1 of 1.000, 0.667 and 0.986 for clean, noisy and missing data. Forest F1 reached 0.767, 0.680 and 0.713 respectively. The narrow advantage on noisy data reversed the local result. Fixed seeds do not fix HTTP timings.
