#!/bin/sh
set -eu
cd "$(git rev-parse --show-toplevel)"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
base=hardware/phoenix-g1/migration-rk3562
checkpoint="$base/experiments/phy-power-parallel/layout-c1612-r1503.json"
board="$base/experiments/phy-power-parallel/runs/c1612-r1503/phy-joint.kicad_pcb"
case_dir="$base/review/i2c0-u10-pullups-mac"
router=hardware/phoenix-g1/tools/route_open_join.py
ki="/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3"
"$ki" "$router" "$board" /dev/null --dry --a R415.1 --b R417.2 \
  --rip 4933eb36 --layers F --grid .05 --margin 1 > "$out/control.json"
try_route() {
  result=0
  "$ki" "$router" "$board" /dev/null --dry --a "$1" --b "$2" \
    --grid .05 --margin 8 --keepout '0,23.5,66.8,100' \
    --keepout '0,0,59.15,100' --keepout '79.8,0,120,100' \
    --keepout '0,0,120,22.15' --keepout '0,34.8,120,100' || result=$?
  test "$result" = 3
}
try_route U10.B1 R415.1 > "$out/sda.json"
try_route U10.A3 R414.1 > "$out/scl.json"
"$ki" "$case_dir/launch.py" "$board" .7 > "$out/launch.jsonl"
"$ki" "$case_dir/launch.py" "$board" 0 > "$out/launch-guard-zero.jsonl"
"$ki" "$base/experiments/usb-current-selector/verify_layout_delta.py" \
  "$checkpoint" --output "$out/usb.json"
cli="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
"$cli" pcb drc --format json -o "$out/native-drc.json" "$board" >&2
"$ki" - "$out" "$board" <<'PY'
from collections import Counter
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
report = {key: json.loads((out / (key + ".json")).read_text())
          for key in ("control", "sda", "scl", "usb")}
for key in ("launch", "launch-guard-zero"):
    report[key] = [json.loads(line) for line in (out / (key + ".jsonl")).read_text().splitlines()]
def signatures(drc):
    return Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"])
            for item in marker["items"]
        )))
        for marker in drc["violations"]
    )

parent = Path(sys.argv[2])
recorded = json.loads(parent.with_name("drc.json").read_text())
native = json.loads((out / "native-drc.json").read_text())
before, after = signatures(recorded), signatures(native)
assert before == after
assert len(native["unconnected_items"]) == len(recorded["unconnected_items"]) == 287
report["native_parent_drc"] = {"open_joins": 287, "matching_uuid_xy": sum(after.values()),
                               "new_signatures": 0, "missing_signatures": 0}

import pcbnew
board = pcbnew.LoadBoard(str(parent))
board.BuildConnectivity()

def pad(key):
    ref, number = key.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)

pairs = [("U10.B1", "R415.1"), ("U10.A3", "R414.1"), ("R415.1", "R417.2"),
         ("R414.1", "R416.2"), ("R415.2", "U4.2"), ("R414.2", "U4.1")]
report["parent_i2c_pairs"] = {
    f"{a}–{b}": pad(b).m_Uuid.AsString() in {
        item.m_Uuid.AsString() for item in board.GetConnectivity().GetConnectedItems(pad(a))
    } for a, b in pairs
}
print(json.dumps(report, indent=2, ensure_ascii=False))
PY
