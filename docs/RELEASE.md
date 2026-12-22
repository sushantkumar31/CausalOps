# CausalOps 1.0.0-rc.1 | Local release candidate

December 22, 2026

## What ships

A Python 3.12 source distribution with five commerce workers, loopback dashboard, SQLite history, protected fault controls, recovery approval, trace explorer, statistical monitors, recorded experiments and a standalone read-only demo. The ZIP does not include an existing operator database, browser profile, virtual environment, trained model or Git metadata.

## Start and stop

Extract the archive. In the extracted directory run python app.py. Open http://127.0.0.1:8765 and use Ctrl+C to stop. For a fresh run use a new LAB_DB filename. Existing incident databases are retained. Startup adds missing tables and escalates unfinished recent incidents. Back up an existing database before using a different version.

## Verification

On Windows 11 with Python 3.12.10 the local integration suite passed 33 tests with one SDK skip. The dependency-free path skips both optional tests. Both UI scripts compiled with Node 24. Edge ran the injection, search, trace, pause, resume, dry-run, approval, verification, signal and experiment checks on a disposable database. See browser-test.txt, tests.txt and AUDIT.md.

## Release decision

Local evaluation only. The optional ML baseline runs separately. Only the recorded demo is intended for static viewing. All four jobs passed on Ubuntu and Windows with Python 3.11 and 3.12 in [GitHub Actions run 51133284012](https://github.com/sushantkumar31/CausalOps/actions/runs/51133284012) at b10623e. The Ubuntu 3.12 log confirms all 34 tests passed with FastAPI and OpenTelemetry installed. Both Windows jobs also passed desktop and mobile browser checks. No stable tag or license was selected. See KNOWN_ISSUES.md for the remaining gates.
