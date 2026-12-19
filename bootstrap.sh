#!/usr/bin/env bash
set -euo pipefail

for cmd in curl tar bash; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: required command '$cmd' is not installed." >&2
    exit 1
  fi
done

SOURCE_REF="${DEVFLOW_REF:-}"
REPO="${DEVFLOW_REPO:-thaihai-swe/corebase-devflow}"
REF="${DEVFLOW_REF:-main}"
archive_ref="refs/heads/$REF"
if [[ "$REF" =~ ^[0-9a-fA-F]{40}$ ]]; then
  archive_ref="$REF"
  : "${DEVFLOW_SHA256:?Pinned installation requires a trusted DEVFLOW_SHA256}"
fi
if [[ -n "${DEVFLOW_ARCHIVE_URL:-}" ]]; then
  ARCHIVE_URL="$DEVFLOW_ARCHIVE_URL"
  : "${DEVFLOW_SHA256:?Custom archive requires a trusted DEVFLOW_SHA256}"
elif [[ -n "$SOURCE_REF" || -n "${DEVFLOW_REPO:-}" ]]; then
  # Explicit source checkout compatibility only. Never fall back to this on a kit failure.
  ARCHIVE_URL="https://github.com/${REPO}/archive/${archive_ref}.tar.gz"
else
  ARCHIVE_URL="${DEVFLOW_DOWNLOAD_BASE:-https://thaihai-swe.github.io/corebase-devflow/downloads}/kit.tar.gz"
  DEVFLOW_SHA256="${DEVFLOW_SHA256:-$(curl -fsSL "$ARCHIVE_URL.sha256")}"
fi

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
# A piped bootstrap consumes stdin itself. Read guided answers from the terminal.
if [[ ! -t 0 && -t 1 ]] && { [[ $# == 0 ]] || [[ $# == 2 && $1 == --target ]] || [[ $# == 1 && $1 == --target=* ]]; }; then
  bash "$TMP/kit/install.sh" "$@" --interactive </dev/tty
else
  bash "$TMP/kit/install.sh" "$@"
fi
