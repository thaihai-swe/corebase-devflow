#!/usr/bin/env bash
set -euo pipefail

REPO="${DEVFLOW_REPO:-thaihai-swe/corebase-devflow}"
REF="${DEVFLOW_REF:-main}"
archive_ref="refs/heads/$REF"
if [[ "$REF" =~ ^[0-9a-fA-F]{40}$ ]]; then
  archive_ref="$REF"
  : "${DEVFLOW_SHA256:?Pinned installation requires a trusted DEVFLOW_SHA256}"
fi
ARCHIVE_URL="${DEVFLOW_ARCHIVE_URL:-https://github.com/${REPO}/archive/${archive_ref}.tar.gz}"

for cmd in curl tar bash; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: required command '$cmd' is not installed." >&2
    exit 1
  fi
done

TMP="$(mktemp -d "${TMPDIR:-/tmp}/corebase-devflow.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT INT TERM

curl -fsSL --output "$TMP/archive.tar.gz" -- "$ARCHIVE_URL"
if [[ -n "${DEVFLOW_SHA256+x}" ]]; then
  "${PYTHON:-python3}" - "$TMP/archive.tar.gz" "$DEVFLOW_SHA256" <<'PYTHON'
import hashlib
import sys

digest = hashlib.sha256()
with open(sys.argv[1], 'rb') as archive:
    for block in iter(lambda: archive.read(1024 * 1024), b''):
        digest.update(block)
if digest.hexdigest() != sys.argv[2].lower():
    sys.exit('Archive SHA-256 mismatch')
PYTHON
fi
mkdir "$TMP/kit"
tar -xzf "$TMP/archive.tar.gz" -C "$TMP/kit" --strip-components=1
bash "$TMP/kit/install.sh" "$@"
