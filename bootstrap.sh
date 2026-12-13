#!/usr/bin/env bash
set -euo pipefail

REPO="${DEVFLOW_REPO:-thaihai-swe/corebase-devflow}"
REF="${DEVFLOW_REF:-main}"
ARCHIVE_URL="${DEVFLOW_ARCHIVE_URL:-https://github.com/${REPO}/archive/refs/heads/${REF}.tar.gz}"

for cmd in curl tar bash; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: required command '$cmd' is not installed." >&2
    exit 1
  fi
done

TMP="$(mktemp -d "${TMPDIR:-/tmp}/corebase-devflow.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT INT TERM

curl -fsSL "$ARCHIVE_URL" | tar -xz -C "$TMP" --strip-components=1
bash "$TMP/install.sh" "$@"
