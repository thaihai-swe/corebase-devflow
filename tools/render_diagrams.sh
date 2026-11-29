#!/usr/bin/env zsh
set -euo pipefail

root=${0:A:h:h}
python3 "$root/tools/generate_diagrams.py"
for source in "$root"/docs/diagrams/source/*.svg; do
  output="$root/docs/diagrams/${source:t:r}.png"
  sips -s format png "$source" --out "$output" >/dev/null
done
python3 "$root/tools/generate_diagrams.py" --check
