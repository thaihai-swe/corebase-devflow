#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
usage() {
  cat <<'EOF'
Usage: bash /path/to/devflow/install.sh --host codex|claude|cursor [--target PATH] [--apply|--dry-run|--validate|--uninstall] [--no-init]
Defaults: --target . --apply --init. Only --host is required.
--target . resolves relative to the directory where you run the command, not to install.sh.
Python 3.9+ is required. Runtime, launcher and state are stored under .devflow/.
EOF
}
TARGET="."; HOST=""; MODE="apply"; INIT=true
while (($#)); do
  case "$1" in
    --target) [[ $# -ge 2 ]] || { usage; exit 2; }; TARGET="$2"; shift 2;;
    --host) [[ $# -ge 2 ]] || { usage; exit 2; }; HOST="$2"; shift 2;;
    --dry-run) MODE="plan"; shift;;
    --apply) MODE="apply"; shift;;
    --validate) MODE="validate"; shift;;
    --uninstall) MODE="uninstall"; shift;;
    --init) INIT=true; shift;;
    --no-init) INIT=false; shift;;
    -h|--help) usage; exit 0;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2;;
  esac
done
[[ -n "$HOST" ]] || { echo '--host is required' >&2; usage; exit 2; }
[[ "$HOST" == codex || "$HOST" == claude || "$HOST" == cursor ]] || { echo 'Unsupported host' >&2; exit 2; }
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; assert sys.version_info >= (3,9), "Requires Python 3.9+"'
# The importer is sourced from install.sh itself; --target is resolved from caller CWD.
export PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}"
"$PYTHON" -m specharness "install-$MODE" --root "$TARGET" --host "$HOST"
if [[ "$MODE" == apply && "$INIT" == true ]]; then
  "$PYTHON" -m specharness workspace-apply --root "$TARGET"
elif [[ "$MODE" == plan && "$INIT" == true ]]; then
  "$PYTHON" -m specharness workspace-plan --root "$TARGET"
fi
