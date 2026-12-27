# Source from project root in a fresh shell. Only this shell and children change.
export NODE_PATH="${NODE_PATH:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules}"
export HOME="$PWD/.local" TMPDIR="$PWD/.local" PLAYWRIGHT_BROWSERS_PATH="$PWD/.local/browser"
export PATH="$PWD/.local/venv/bin:$PWD/.local/.dapr/bin:$PATH"
export LC_ALL=C GOMAXPROCS=2 DAPR_HOST_IP=127.0.0.1 DAPR_HTTP_PORT=36421 DAPR_GRPC_PORT=36422
export DAPR_HTTP_ENDPOINT=http://127.0.0.1:36421 DAPR_GRPC_ENDPOINT=127.0.0.1:36422
export PYTHONPATH="$PWD" DEVDASHBOARD_TELEMETRY_OPTOUT=true
