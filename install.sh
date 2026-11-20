#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "Python 3.9+ is required for installation and optional runtime utilities. Set PYTHON to its executable." >&2
  exit 1
fi
"$PYTHON" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else "Python 3.9+ is required")'
exec "$PYTHON" "$HERE/tools/install_skills.py" "$@"
