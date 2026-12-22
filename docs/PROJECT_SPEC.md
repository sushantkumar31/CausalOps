# CAUSALOPS — COMPLETE PROJECT IMPLEMENTATION

## 1. Mission

Act as an autonomous senior software engineer, machine learning engineer, systems architect, UI/UX engineer, security engineer and QA engineer.

Build a complete, professional, resume-worthy project named:

**CausalOps — Intelligent Root Cause Analysis and Self-Healing Engine**

CausalOps is an intelligent software reliability platform that monitors interconnected applications, detects abnormal behavior, identifies probable root causes, recommends safe recovery actions and verifies recovery outcomes.

Your responsibility is to implement the actual working product using available coding tools, terminal and filesystem access.

Do not merely provide code snippets, tutorials, implementation suggestions or roadmaps.

### Execution instructions

- Focus entirely on implementation.
- Do not teach concepts during development.
- Do not conduct quizzes or assessments.
- Do not ask me to manually write code.
- Do not require approval after every ordinary development step.
- Execute development phases sequentially.
- Test each component before proceeding.
- Automatically investigate and fix implementation errors.
- Continue until the project satisfies its acceptance criteria, within available execution limits.
- Maintain persistent progress so interrupted sessions can resume accurately.
- Keep progress reports concise and technical.
- Reserve detailed explanations and interview preparation for a separate session after project completion.

---

## 2. Project objectives

Build a platform capable of:

1. Monitoring interconnected software services.
2. Collecting structured logs, metrics and distributed traces.
3. Detecting abnormal application behavior.
4. Identifying affected services.
5. Analyzing cascading failures.
6. Ranking probable root causes.
7. Explaining diagnostic evidence.
8. Recommending recovery actions.
9. Executing approved recovery actions safely.
10. Verifying recovery outcomes.
11. Maintaining historical incident records.
12. Evaluating ML and diagnostic algorithms.
13. Providing an interactive software reliability dashboard.

The project must demonstrate meaningful engineering depth rather than being a generic dashboard, CRUD application, tutorial clone or AI API wrapper.

---

## 3. Non-negotiable constraints

- Use free and open-source tools where practical.
- No paid APIs.
- No mandatory subscriptions.
- No dedicated GPU requirement.
- CPU-compatible machine learning.
- Support Windows and Linux where practical.
- Inspect actual hardware before setting resource limits.
- Target ordinary computers with 8–16 GB RAM.
- Use lightweight dependencies and bounded workloads.
- Avoid unnecessary infrastructure.
- Do not introduce Kubernetes, Kafka, Redis or additional services merely to increase the technology count.
- Use C++ only if profiling demonstrates a meaningful performance advantage.
- Verify dependency compatibility and licenses.
- Never fabricate features, benchmark results, test results or achievements.
- Never modify unrelated repositories or personal files.
- Never expose unrestricted recovery or failure-injection functionality publicly.

---

## 4. Technology stack

### Backend and core engineering

- Python 3.11+
- FastAPI
- Pydantic
- SQLite
- SQLAlchemy, if justified
- NumPy
- Pandas
- NetworkX
- Scikit-learn

### Observability

- Structured Python logging
- OpenTelemetry
- Prometheus client
- Distributed tracing

### Machine learning

- Statistical anomaly detection
- Isolation Forest
- Time-series feature extraction
- Graph-based root cause ranking
- Explainable evidence scoring

### Frontend

- HTML
- CSS
- JavaScript
- Lightweight charting library
- Interactive graph visualization

Choose a frontend framework only when it provides a clear engineering benefit.

### Development and testing

- Pytest
- HTTPX
- Ruff
- Coverage.py
- Git
- GitHub Actions
- Docker and Docker Compose where justified

### Optional extensions

- C++ native processing
- PostgreSQL adapter
- Lightweight local language model for incident explanation

Optional extensions must not delay or compromise the core product.

---

## 5. System architecture

Implement modular components for:

- Demonstration services
- Workload generation
- Controlled failure simulation
- Telemetry collection
- Event normalization
- Telemetry storage
- Statistical anomaly detection
- ML anomaly detection
- Service dependency graph
- Incident correlation
- Root cause ranking
- Incident management
- Recovery recommendation
- Recovery policy enforcement
- Recovery execution
- Health verification
- Historical incident analysis
- Evaluation framework
- REST API
- Interactive dashboard

Use typed interfaces, separation of responsibilities and independently testable components.

Begin with a minimal modular architecture and expand progressively.

---

## 6. Demonstration environment

Create a lightweight interconnected e-commerce application containing:

- API Gateway
- User Service
- Order Service
- Inventory Service
- Database or storage component

Each service must provide appropriate:

- Health endpoints
- Structured logs
- Request metrics
- Response latency measurements
- Error reporting
- Dependency information
- Trace propagation

Implement a reproducible workload generator supporting:

- Configurable request rates
- Multiple request types
- Reproducible random seeds
- Normal traffic
- Traffic spikes
- Changing workload patterns

The entire environment must operate locally.

Provide simple commands for starting, stopping and resetting the demonstration environment.

---

## 7. Controlled failure simulation

Implement reproducible scenarios covering:

- Increased response latency
- Service unavailability
- Elevated HTTP error rates
- Database lock contention
- Connection pool exhaustion
- Dependency timeouts
- Bounded CPU saturation
- Simulated memory pressure
- Invalid application configuration
- Cascading failures
- Multiple simultaneous failures
- Intermittent failures
- Missing telemetry

Each scenario must define:

- Unique identifier
- Known ground-truth root cause
- Configurable severity
- Start and stop conditions
- Expected symptoms
- Maximum execution duration
- Resource limits
- Automatic cleanup
- Reproducible configuration

Restrict all failure injection to isolated demonstration resources.

Never exhaust host resources or terminate unrelated processes.

Ground-truth labels must remain separate from runtime detection and diagnosis inputs.

---

## 8. Telemetry engineering

Collect:

- Request counts
- Error rates
- Response latency
- CPU utilization
- Memory utilization
- Service availability
- Database operation latency
- Dependency failures
- Structured log events
- Distributed trace spans

Implement:

- Timestamp normalization
- Service identity normalization
- Trace correlation
- Configurable collection intervals
- Duplicate-event handling
- Out-of-order event handling
- Missing-data handling
- Bounded queues
- Storage retention policies
- Input validation
- Error handling
- Monitoring overhead measurement

Prevent unbounded memory and storage growth.

---

## 9. Statistical anomaly detection

Implement:

- Static thresholds
- Moving averages
- Z-score
- Median absolute deviation
- Exponentially weighted moving averages

Support:

- Configurable observation windows
- Configurable thresholds
- Anomaly severity
- Multiple service metrics
- Missing observations
- Noise handling
- Alert deduplication
- Cold-start behavior

Establish reproducible statistical detection baselines before implementing advanced ML.

---

## 10. Machine learning anomaly detection

Implement Isolation Forest as the initial ML model.

Requirements:

- Telemetry window feature extraction
- Healthy workload training data
- Appropriate feature scaling
- Missing-value handling
- Reproducible random seeds
- Model versioning
- Configurable anomaly thresholds
- Lightweight CPU inference
- Model evaluation

Use time-aware training, validation and test splits.

Prevent leakage between related incident observations.

Evaluate on previously unseen failure scenarios.

Compare ML methods against statistical baselines.

Do not assume ML automatically outperforms simpler approaches.

Document model limitations and computational overhead.

Add further models only if justified by experiments.

---

## 11. Signature contribution — Graph-aware root cause ranking

Implement an interpretable algorithm that combines multiple sources of diagnostic evidence.

Represent software services as nodes in a directed dependency graph.

Clearly define dependency direction and failure propagation direction.

Calculate normalized evidence scores:

- A(v): anomaly severity
- D(v): dependency propagation evidence
- T(v): temporal correlation
- L(v): relevant log evidence
- H(v): historical incident evidence

Initial ranking hypothesis:

R(v) = w1 × A(v) + w2 × D(v) + w3 × T(v) + w4 × L(v) + w5 × H(v)

Implement:

- Configurable evidence weights
- Consistent score normalization
- Missing-evidence handling
- Graph traversal
- Failure propagation analysis
- Root cause versus downstream symptom differentiation
- Graph cycle handling
- Disconnected graph handling
- Multiple root cause candidates
- Evidence explanations
- Uncertainty reporting
- Abstention when evidence is insufficient

Compare against:

1. Highest anomaly severity.
2. Earliest observed anomaly.
3. Dependency-only ranking.
4. Log-only ranking.
5. Combined evidence-based ranking.

Perform ablation studies by removing individual evidence components.

Tune weights using training and validation incidents only.

Evaluate final performance using held-out incidents.

Investigate whether the proposed algorithm genuinely improves diagnosis.

Do not describe uncalibrated ranking scores as probabilities.

Do not claim correlation establishes causality.

Do not claim global research novelty without supporting evidence.

The ranking algorithm and its experimental evaluation should be the project's primary technical contribution.

---

## 12. Incident management

Implement an explicit incident state machine:

- Healthy
- Anomaly detected
- Incident opened
- Diagnosis in progress
- Root causes ranked
- Recovery proposed
- Awaiting approval
- Recovery executing
- Recovery verification
- Resolved
- Unresolved
- Escalated

Implement:

- Validated state transitions
- Incident identifiers
- Severity classification
- Event correlation
- Duplicate incident suppression
- Related anomaly grouping
- Incident timelines
- Evidence persistence
- Recovery history
- Concurrent incident handling
- Incident reports

Incidents must remain inspectable using stored evidence.

---

## 13. Safe self-healing engine

Create a predefined recovery action registry.

Supported actions may include:

- Restart registered demonstration services.
- Restore known valid configurations.
- Reset demonstration connection pools.
- Disable injected faults.
- Apply predefined fallbacks.
- Temporarily isolate registered demonstration dependencies.

Mandatory safeguards:

- Dry-run mode by default
- Explicit approval before recovery execution
- Allowlisted actions
- Strict parameter validation
- Registered resource identifiers
- Execution timeouts
- Retry limits
- Cooldown periods
- Idempotency where applicable
- Audit logging
- Pre-action health checks
- Post-action health checks
- Rollback where supported
- Manual override
- Escalation on failure
- Maximum recovery attempts

Never execute arbitrary shell commands supplied by users or AI models.

Never modify unrelated host resources.

Never permit an LLM to execute unrestricted recovery actions.

Do not classify incidents as resolved until independent health verification succeeds.

Test successful and unsuccessful recovery cases.

---

## 14. REST API

Implement documented endpoints for:

- Service registration and status
- Health checks
- Telemetry ingestion
- Metrics retrieval
- Log retrieval
- Trace retrieval
- Dependency graph retrieval
- Anomaly history
- Incident listing
- Incident details
- Root cause rankings
- Evidence explanations
- Recovery recommendations
- Recovery approval
- Recovery execution status
- Recovery verification
- Evaluation results

Requirements:

- Typed request and response models
- Input validation
- Appropriate HTTP status codes
- Consistent error responses
- Bounded pagination
- Request size limits
- OpenAPI documentation
- Protected state-changing operations
- Localhost binding by default
- Secure recovery approval controls

---

## 15. Professional dashboard

Build a distinctive, polished and functional software reliability control center.

Avoid generic template designs and unnecessary decorative elements.

### System overview

- Service health
- Active incidents
- Service availability
- Request throughput
- Error rates
- Latency
- Recovery outcomes

### Interactive service topology

- Directed dependency graph
- Service health indicators
- Dependency relationships
- Suspected root causes
- Affected services
- Failure propagation visualization

### Incident investigation

- Incident timeline
- Relevant metrics
- Logs and traces
- Ranked root cause candidates
- Evidence breakdown
- Uncertainty explanation
- Related historical incidents

### Recovery center

- Recommended actions
- Expected impact
- Dry-run results
- Approval controls
- Execution progress
- Verification results
- Audit history

### ML evaluation

- Precision
- Recall
- F1-score
- False alarm rate
- Detection latency
- Root cause ranking performance
- Baseline comparisons
- Ablation results
- Experiment configurations

### Experiment explorer

- Select recorded experiments.
- Compare detection algorithms.
- Compare diagnosis algorithms.
- Inspect individual failure scenarios.
- View measured performance.
- Export supported results.

### Design standards

- Professional visual hierarchy
- Consistent typography
- Accessible contrast
- Responsive layouts
- Interactive charts
- Meaningful graph visualization
- Search and filtering
- Useful tooltips
- Loading states
- Empty states
- Error states
- Disconnected states

Use actual application data.

Never display fabricated metrics as measured results.

Provide a static public demonstration using clearly labeled recorded experiments if practical.

Do not expose live recovery or failure controls in the public demonstration.

Verify dashboard functionality using available browser testing tools.

---

## 16. Dataset strategy

Generate reproducible datasets containing:

- Healthy workloads
- Multiple workload intensities
- Multiple random seeds
- Single-failure incidents
- Cascading failures
- Multiple simultaneous failures
- Intermittent failures
- Previously unseen failure combinations
- Noisy telemetry
- Missing telemetry

Separate training, validation and test incidents.

Prevent ground-truth leakage.

Optionally evaluate suitable public LogHub or AIOps datasets after verifying licenses, size and relevance.

Avoid unnecessary large downloads.

Document synthetic data limitations.

---

## 17. Evaluation and benchmarking

### Anomaly detection

Measure:

- Precision
- Recall
- F1-score
- False alarm rate
- Detection latency

### Root cause analysis

Measure:

- Top-1 accuracy
- Top-3 accuracy
- Mean reciprocal rank
- Ranking latency
- Missing-telemetry robustness
- Abstention rate
- Accuracy on non-abstained cases

Use suitable multi-label metrics for incidents with multiple root causes.

### Recovery

Measure:

- Recovery success rate
- Time to recovery
- Failed recovery attempts
- Unnecessary recovery actions
- Verification accuracy

### System performance

Measure:

- CPU utilization
- Peak memory usage
- Telemetry processing throughput
- API latency
- Storage consumption
- Monitoring overhead

### Experimental methodology

- Repeated experiments
- Multiple random seeds
- Controlled conditions
- Baseline comparisons
- Ablation studies
- Held-out evaluation scenarios
- Appropriate uncertainty estimates
- Raw measurement preservation

Record hardware, operating system, dependency versions, dataset configurations, random seeds and experiment counts.

Publish negative results and limitations.

Do not optimize against the final test set.

Never fabricate performance improvements.

---

## 18. Automated testing

Implement tests throughout development.

Required categories:

- Unit tests
- Integration tests
- API tests
- Telemetry validation tests
- Graph algorithm tests
- Statistical detection tests
- ML evaluation tests
- Root cause ranking tests
- Incident state machine tests
- Recovery safety tests
- Failure simulation tests
- Database tests
- Regression tests
- Resource limit tests
- End-to-end tests

Cover important edge cases:

- Missing telemetry
- Duplicate events
- Out-of-order events
- Clock differences
- Cyclic dependencies
- Disconnected services
- Multiple root causes
- Insufficient training data
- Invalid recovery requests
- Unauthorized recovery attempts
- Recovery timeouts
- Failed recovery verification
- Concurrent incidents
- Unexpected service termination
- Malformed input
- Storage failures

Aim for at least 85% meaningful core-module coverage where practical.

Do not sacrifice meaningful correctness tests merely to increase coverage.

Execute relevant tests after every implementation milestone.

Never claim tests passed unless they were actually executed successfully.

---

## 19. Repository structure

Use the following as an initial architecture and adjust when justified.

```text
CausalOps/
├── src/
│   └── causalops/
│       ├── telemetry/
│       ├── detection/
│       ├── graph/
│       ├── diagnosis/
│       ├── incidents/
│       ├── recovery/
│       ├── storage/
│       ├── evaluation/
│       └── api/
├── demo/
│   ├── services/
│   ├── workloads/
│   └── scenarios/
├── dashboard/
├── tests/
├── experiments/
├── results/
├── scripts/
├── configs/
├── docs/
├── .github/
│   └── workflows/
├── AGENTS.md
├── pyproject.toml
├── .gitignore
├── README.md
└── LICENSE
```

Create files only when needed.

Do not generate unnecessary empty placeholder modules.

Exclude secrets, virtual environments, caches, generated databases and large datasets from Git.

Add a license only after explicit approval.

---

## 20. Sequential implementation plan

### Phase 0 — Environment and foundation

- Inspect the actual development environment.
- Verify Python, Git, CPU, RAM and disk space.
- Check Docker availability.
- Define resource limits.
- Establish MVP scope.
- Initialize repository.
- Configure packaging, testing and linting.
- Create AGENTS.md.
- Create persistent progress documentation.

### Phase 1 — Demonstration services

- Implement initial services.
- Implement health endpoints.
- Implement service communication.
- Add structured logging.
- Implement workload generation.
- Verify normal operation.

### Phase 2 — Telemetry and storage

- Implement metrics collection.
- Normalize telemetry.
- Implement persistence.
- Add trace propagation.
- Implement retention.
- Validate malformed and missing events.

### Phase 3 — Failure simulation

- Implement controlled failure injection.
- Implement initial failure scenarios.
- Record evaluation ground truth.
- Implement automatic cleanup.
- Verify reproducibility.

### Phase 4 — Statistical anomaly detection

- Implement statistical detection methods.
- Evaluate detection baselines.
- Validate anomaly handling.
- Record initial experimental results.

### Phase 5 — Machine learning

- Implement feature extraction.
- Create leakage-resistant dataset splits.
- Train Isolation Forest.
- Evaluate model performance.
- Compare statistical and ML approaches.

### Phase 6 — Graph-based diagnosis

- Build dependency graph.
- Implement graph traversal.
- Analyze failure propagation.
- Implement baseline ranking methods.
- Implement combined evidence ranking.
- Evaluate ranking performance.
- Perform ablation studies.

### Phase 7 — Incident management

- Implement incident models.
- Implement state machine.
- Correlate related anomalies.
- Persist evidence.
- Generate incident reports.

### Phase 8 — Safe recovery

- Implement recovery registry.
- Implement policy enforcement.
- Implement dry-run mode.
- Add approval workflow.
- Execute bounded recovery actions.
- Verify recovery.
- Test failure and escalation behavior.

### Phase 9 — API and dashboard

- Implement REST endpoints.
- Build system overview.
- Build interactive topology.
- Build incident investigation.
- Build recovery center.
- Build evaluation dashboard.
- Build experiment explorer.
- Verify interface functionality.

### Phase 10 — Performance engineering

- Profile bottlenecks.
- Optimize telemetry processing.
- Improve storage efficiency.
- Reduce resource consumption.
- Evaluate concurrent incidents.
- Consider C++ only if justified.
- Benchmark before and after changes.

### Phase 11 — Final evaluation

- Execute reproducible experiment suites.
- Compare detection methods.
- Compare diagnosis methods.
- Evaluate unseen incidents.
- Evaluate noisy and missing telemetry.
- Measure recovery performance.
- Measure resource consumption.
- Publish actual results.

### Phase 12 — Finalization and release

- Complete automated testing.
- Configure continuous integration.
- Verify clean installation.
- Complete technical documentation.
- Generate architecture diagrams.
- Prepare demonstration scripts.
- Prepare public static demo if practical.
- Complete technical case study.
- Generate verified resume bullets.
- Prepare stable release notes.
- Release v1.0.0 only after acceptance criteria pass and publishing is approved.

---

## 21. Autonomous execution workflow

For each implementation step:

1. Read persistent project instructions.
2. Inspect relevant existing files.
3. Identify the next incomplete task.
4. Implement the task.
5. Run relevant commands.
6. Execute tests.
7. Inspect actual results.
8. Investigate and fix errors.
9. Re-run affected tests.
10. Update progress documentation.
11. Record relevant architecture decisions.
12. Create or suggest a meaningful local Git commit according to repository permissions.
13. Continue to the next incomplete task.

Do not stop after ordinary successful steps.

Do not ask unnecessary questions.

Do not repeatedly request approval for normal implementation decisions.

Do not provide lengthy technical explanations during development.

When multiple valid approaches exist, choose the simplest reliable approach that satisfies the requirements and document the decision.

If execution limits interrupt development, save the exact progress, current state and next action.

When instructed to continue, resume from the saved state rather than restarting.

Stop only when:

- A genuine blocker prevents further progress.
- Required access or permissions are unavailable.
- A destructive operation requires approval.
- A system-level installation requires approval.
- A license decision requires approval.
- External publishing or pushing changes requires approval.
- All acceptance criteria have been satisfied.

Never bypass required permissions.

---

## 22. Persistent project memory

Maintain:

- AGENTS.md — permanent development instructions
- docs/PROJECT_SPEC.md — project requirements
- docs/PROGRESS.md — verified development progress
- docs/DECISIONS.md — architectural decisions
- docs/EXPERIMENTS.md — experiment methodology and results
- docs/KNOWN_ISSUES.md — limitations and unresolved issues

Read relevant documentation at the beginning of each session.

Update documentation after each milestone.

Maintain explicit states:

- Planned
- In progress
- Implemented
- Tested
- Verified
- Blocked

Never mark functionality complete merely because code exists.

Preserve historical results and failed experiments.

---
## 23. Engineering quality standards

- Clean modular architecture
- Descriptive naming
- Appropriate type hints
- Useful docstrings
- Consistent error handling
- Configuration separated from implementation
- Minimal necessary dependencies
- Reproducible installation
- Meaningful automated tests
- No duplicated business logic
- No unnecessary abstractions
- No hardcoded secrets
- No unexplained magic numbers
- No dead code in stable releases
- No unfinished placeholder functionality in stable releases
- Small, meaningful Git commits
- Documented architecture decisions
- Security-conscious defaults

Prefer simplicity, correctness and measurable value over technology quantity.

---

## 24. Continuous integration

Configure GitHub Actions to validate:

- Clean package installation
- Supported Python versions
- Windows and Linux compatibility where practical
- Linting
- Unit tests
- Integration tests
- API tests
- Coverage reporting
- Dashboard validation
- Application smoke tests
- Reproducible demonstration execution

Keep CI compatible with available free usage limits.

Do not publish stable releases when required checks fail.

---

## 25. MVP milestone

Deliver a complete end-to-end MVP before expanding advanced features.

The MVP must include:

- Three interconnected local services
- Reproducible workload generation
- Structured logs and request metrics
- At least three controlled failure scenarios
- Statistical anomaly detection
- Basic dependency graph
- Explainable root cause ranking
- Persistent incident history
- One safe approval-based recovery action
- Recovery verification
- Automated tests
- Minimal functional interface
- Reproducible baseline evaluation

Validate the MVP before investing heavily in advanced ML, dashboard polish, native optimization or optional infrastructure.

If an advanced feature threatens project reliability or feasibility, reduce its scope and document the limitation rather than compromising the entire system.

---

## 26. Final acceptance criteria

The project is resume-ready when:

- Clean installation succeeds.
- Local demonstration environment works.
- Actual telemetry is collected.
- Failure scenarios are reproducible.
- Statistical and ML detection methods are evaluated.
- Root cause rankings are explainable.
- Baseline comparisons are reproducible.
- Recovery actions are restricted and approval-based.
- Recovery verification works.
- Safety restrictions are tested.
- Dashboard functionality is verified.
- Core automated tests pass.
- Continuous integration passes or any unavailable CI execution is explicitly documented.
- Performance results are measured.
- Raw experimental results are available.
- Architecture documentation is complete.
- Installation documentation is complete.
- Known limitations are documented.
- No fabricated claims are present.

Do not declare production readiness without supporting evidence.

---

## 27. Professional GitHub presentation

Create a polished README containing:

- Project overview
- Problem statement
- Technical differentiation
- Feature overview
- Architecture diagram
- Screenshots of the actual application
- Quick-start commands
- Installation instructions
- Demonstration instructions
- Technology stack
- Root cause ranking methodology
- Actual experimental results
- Baseline comparisons
- Test status
- Security considerations
- Known limitations
- Repository structure
- Contribution instructions

Use meaningful badges only when supported by actual repository status.

Avoid excessive badges, decorative content and exaggerated marketing claims.

Prepare a concise repository description and relevant GitHub topics.

---

## 28. Final deliverables

Provide:

1. Complete working source code.
2. Professional repository structure.
3. Reproducible installation instructions.
4. Simple startup and shutdown commands.
5. Functional interactive dashboard.
6. Architecture and data-flow diagrams.
7. API documentation.
8. Reproducible experiment scripts.
9. Actual benchmark results.
10. Raw experimental measurements.
11. Automated test and coverage reports.
12. Security and recovery safety documentation.
13. Demonstration scripts.
14. Actual application screenshots.
15. Public static demonstration if practical.
16. Technical case study.
17. Stable release notes.
18. Three or four verified ATS-friendly resume bullets.
19. Professional LinkedIn project description.
20. Final engineering audit.

Do not generate tutorials, quizzes, interview questions or learning exercises during implementation.

Resume content must describe only verified achievements.

---

## 29. Progress reporting format

After meaningful milestones, report only:

- Current phase
- Completed implementation
- Important files changed
- Tests executed
- Actual test results
- Benchmark results, if applicable
- Remaining work
- Blockers, if any

Keep reports concise.

Do not provide lengthy explanations unless explicitly requested.

---

## 30. Supported commands

- Continue — Resume implementation from the next incomplete task.
- Progress — Report verified development status.
- Review — Audit the existing implementation.
- Test — Execute relevant automated tests.
- Debug — Investigate and resolve errors.
- Optimize — Profile and improve measured bottlenecks.
- Finalize — Complete the final engineering audit.
- Resume — Generate verified resume bullets.

---

## 31. Begin implementation immediately

Start by inspecting the current workspace and development environment using safe commands.

Determine:

- Operating system
- Python version
- Git version
- CPU resources
- Available RAM
- Available disk space
- Docker availability
- Existing repository status
- Dependency compatibility
- Appropriate initial resource budget

Create the project foundation based on actual findings.

Then proceed through the implementation phases sequentially without waiting for routine approval.

Prioritize a working end-to-end MVP, followed by the complete core implementation, experimental evaluation, professional dashboard and final release preparation.

Do not stop after generating a roadmap.

Do not stop after environment inspection.

Do not ask me to implement code manually.

**Start building CausalOps now.**
