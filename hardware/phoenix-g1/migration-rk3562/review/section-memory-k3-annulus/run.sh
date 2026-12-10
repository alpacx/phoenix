#!/usr/bin/env bash
# From the repository root, with a new empty private scratch.
set -euo pipefail
w=$(realpath "${1:?empty scratch}")
r=hardware/phoenix-g1/migration-rk3562/review
d=$r/section-memory-k3-annulus
bash "$r/section-memory-f3/run.sh" "$w"
cmp "$w/verification.json" "$r/section-memory-f3/verification.json"
bash "$d/k3_from_parent.sh" "$w"
bash "$d/variants.sh" "$w"
bash "$d/followup.sh" "$w"
bash "$d/trunk.sh" "$w"
bash "$d/package.sh" "$w"
python3 "$d/summarize.py" "$w"
