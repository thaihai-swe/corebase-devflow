#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
usage() {
  cat <<'EOF'
Usage: ./install.sh --target PATH --host codex|claude|cursor [--dry-run|--apply|--validate|--uninstall] [--init]
Defaults to --dry-run. --init is allowed only with --apply and runs workspace-apply after skill installation.
Python 3.9+ is required. The full runtime, templates and skills are installed within the target host directory.
EOF
}
TARGET=""; HOST=""; MODE="plan"; INIT=false
while (($#)); do
  case "$1" in
    --target) [[ $# -ge 2 ]] || { usage; exit 2; }; TARGET="$2"; shift 2;;
    --host) [[ $# -ge 2 ]] || { usage; exit 2; }; HOST="$2"; shift 2;;
    --dry-run) MODE="plan"; shift;;
    --apply) MODE="apply"; shift;;
    --validate) MODE="validate"; shift;;
    --uninstall) MODE="uninstall"; shift;;
    --init) INIT=true; shift;;
    -h|--help) usage; exit 0;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2;;
  esac
done
[[ -n "$TARGET" && -n "$HOST" ]] || { usage; exit 2; }
[[ "$HOST" == codex || "$HOST" == claude || "$HOST" == cursor ]] || { echo 'Unsupported host' >&2; exit 2; }
if [[ "$INIT" == true && "$MODE" != apply ]]; then echo '--init requires --apply' >&2;exit 2;fi
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; assert sys.version_info >= (3,9), "Requires Python 3.9+"'
PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -m specharness "install-$MODE" --root "$TARGET" --host "$HOST"
if [[ "$INIT" == true ]]; then
  PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -m specharness workspace-apply --root "$TARGET"
fi
