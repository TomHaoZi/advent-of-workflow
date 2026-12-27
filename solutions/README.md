# North Pole Station · Advent of Workflow

Twelve independently implemented solutions to [Diagrid’s 2026 challenge series](https://github.com/diagrid-labs/advent-of-workflow/issues). Developed and tested with substantial AI assistance from Codex. The fixtures come from the organizer’s issues. The programs use the Python Dapr Workflow SDK and real local Dapr services. No hosted Diagrid runs or organizer reviews are claimed.

## Review the runs

Each numbered directory holds its official input, Python source, completed instance records and original PNGs from the Diagrid Dapr Dev Dashboard. Open [REVIEW.md](REVIEW.md) for the complete output of every run, evidence links and reviewer notes. Status reflects local checks only. Capture names pair with the JSON files, with two extra Applications views in 11 and 12. Recorded timestamps from the SDK are UTC, and the dashboard displays Shanghai time.

| Day | Mechanism | Local result |
|---|---|---|
| [01](challenge-01) | Chained activities | Ada, 92, GIFT-BIK-0042 |
| [02](challenge-02) | Fan-out and fan-in | 5 built, YOYO rejected, 5,000 g |
| [03](challenge-03) | Event versus timer | Operator 0, timeout 100 |
| [04](challenge-04) | Continue as new | Flight-ready after 4 cycles with 2 alerts |
| [05](challenge-05) | District child workflows | 405 households, 10 loads |
| [06](challenge-06) | Persistent retry counters | 11 attempts, 3 worn tubes, supplier closed |
| [07](challenge-07) | Saga | 3 compensations after pilot retries |
| [08](challenge-08) | Async HTTP management | 4 stages on both runs |
| [09](challenge-09) | In-flight version transition | 7 legs on both versions |
| [10](challenge-10) | Runtime concurrency limit | 12 items, 10,600 g |
| [11](challenge-11) | Remote workshop | 4 paint attempts, quality check passed |
| [12](challenge-12) | Distributed launch | 10 loads, 900 kg, launched |

## Environment

Tested on macOS arm64 using Python 3.12.16, dapr 1.19.1 for Python, daprd and Scheduler 1.19.3, Dapr CLI 1.19.1, Dev Dashboard 0.0.32, Node 22 and Playwright 1.62.1. Scheduler provides placement. SQLite under .local is the shared actor and activity state store. No Docker, Redis server, account or global installation is required.

From the project root in a fresh shell run the following. Sourcing env.sh changes HOME, PATH and temp paths only in that shell and its children. Exit it when finished.

```sh
source env.sh
python -m unittest -v
```

For a fresh installation on an Apple Silicon Mac, create .local/.dapr/bin and a Python 3.12 venv at .local/venv. Install requirements.txt into that venv using pip with --only-binary=:all:. Get the named archives from https://github.com followed by each path in releases.txt. Verify each archive against its SHA-256 there before extracting only dapr, daprd, scheduler and diagrid-dev-dashboard to .local/.dapr/bin. For browser automation, install Playwright 1.62.1 locally, set NODE_PATH to its node_modules directory before sourcing env.sh and run node "$NODE_PATH/playwright/cli.js" install --only-shell chromium after sourcing. Use a dedicated project browser. Browser requests during capture are restricted to loopback.

## Reproduce a run

Use a working copy to preserve the original evidence. Reruns replace the corresponding JSON and captures. Start one station at a time. Source env.sh from the root in both shells. In shell A run python station.py for challenges 1–9, or python station.py 10, 11 or 12 for the selected later challenge. Wait for the local dashboard at http://127.0.0.1:9090 to list healthy apps. Use shell B for the commands below. Stop the station with touch .local/stop and wait for it to exit before switching. It expires after 30 minutes. The supervisor starts only its own child processes and checks its TCP ports first. Scheduler uses 36410–36413, the sidecars use 36421–36423 and 36431–36433, and the mission API uses 36440.

* For 1, 2, 4, 5, 6, 7 and 10, run python run.py 1 with the selected number. Capture with node capture.cjs challenge-01 using the two-digit directory. The shared runner registers only the selected module. Run one at a time.
* For 3 use python run.py 3 operator and python run.py 3 timeout. Capture with node capture.cjs challenge-03 operator and node capture.cjs challenge-03 timeout.
* For 8 run python challenge-08/api.py in a third sourced shell. Run python challenge-08/drive.py in shell B. It makes a separate termination test, drives the main flight, waits through two real 30-second holds, captures the original, reruns from the ignite child creation, captures the rerun, then purges its test instances. Inspect calls.jsonl for the exact sequence. Stop the API with touch .local/stop-api. The server accepts only instances created during that session.
* For 9 run python challenge-09/deploy.py v1 and let the process exit. Then run python challenge-09/deploy.py v2. Capture with node capture.cjs challenge-09 v1 and node capture.cjs challenge-09 v2. The second deployment registers both versions and sends dispatch to both. The deployment log records the boundary.
* For 10 station.py 10 loads challenge-10/config.yaml. The recorded sidecar command is in sidecar.txt. The configured ceiling is three concurrent assemble activities. The run verifies configuration selection and results, without measuring peak concurrency separately.
* For 11 wait for both workers to report Ready in .local/worker-*.log. Run python manage.py 11 start and python manage.py 11 status until awaiting shipment. Within 60 seconds run python manage.py 11 confirm and then python manage.py 11 status until completed.
* For 12 run python manage.py 12 start and python manage.py 12 status until awaiting decision. Use python manage.py 12 pause, status, resume, status, go and status as separate commands with that same prefix. Confirm the suspended state before resuming and wait for completion after go.
* For 11 and 12 capture both views while both apps are live. Run node capture.cjs challenge-11 apps and node capture.cjs challenge-11 with the matching directory. For older instances outside the first dashboard page, open Workflows and search the recorded instance ID manually.

The shared support.py uses Dapr's state HTTP API for attempt counts scoped by instance and item. The fixed fixtures use unique keys within each child or bank. They assume a single writer per key. The project is a local exercise with unauthenticated loopback endpoints. Keep .local private and excluded from any repository.

## Evidence checks

python -m unittest -v checks the fixed outcomes, SDK event assertions for mission control, instance identities, image presence and several error cases. It does not start services or assign official passes. The organizer reviews the linked source, outputs and Dashboard screenshots. See the [submission template](https://github.com/diagrid-labs/advent-of-workflow-leaderboard/blob/main/.github/ISSUE_TEMPLATE/submission.yml).
