#!/bin/bash
set -euo pipefail
out=$1
mkdir -p "$out"
base=hardware/phoenix-g1/migration-rk3562
board="$base/experiments/phy-power-parallel/runs/c1612-r1503/phy-joint.kicad_pcb"
ki=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
router=hardware/phoenix-g1/tools/route_open_join.py
test "$(shasum -a 256 "$board" | awk '{print $1}')" = 4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2
run_screen() {
  local name=$1 status=0
  shift
  "$ki" "$router" "$board" /dev/null --dry "$@" > "$out/$name.json" || status=$?
  test "$status" = 0 || test "$status" = 2 || test "$status" = 3
}
for layer in In2 In3 B; do
  for lane in sda scl; do
    case "$lane" in
      sda) u=U10.B1; r=R417.2 ;;
      scl) u=U10.A3; r=R416.2 ;;
    esac
    run_screen "$lane-$layer" --a "$u" --b "$r" --layers "F,$layer" --grid .025 --margin 1.8 \
      --keepout '0,23.5,66.8,100' --keepout '0,0,59.15,100' --keepout '79.8,0,120,100' \
      --keepout '0,0,120,22.15' --keepout '0,34.8,120,100'
  done
done
