set -eu
layout=/repo/hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
baseline="$layout/runs/eth-cfg-ext"
mkdir -p /tmp/verify/before /tmp/verify/after
for side in before after; do
  for ext in kicad_pro kicad_dru; do
    cp "$baseline/phy-joint.$ext" "/tmp/verify/$side/phy-joint.$ext"
  done
  sed "s@\${KIPRJMOD}@$baseline@g" "$baseline/fp-lib-table" > "/tmp/verify/$side/fp-lib-table"
done
cp "$baseline/phy-joint.kicad_pcb" /tmp/verify/before/phy-joint.kicad_pcb
cp /coupon/chassis-p10-coupon.kicad_pcb /tmp/verify/after/phy-joint.kicad_pcb
for side in before after; do
  kicad-cli pcb drc --format json -o "/work/drc-$side.json" "/tmp/verify/$side/phy-joint.kicad_pcb"
done
python3 -B /work/check.py /tmp/verify/after/phy-joint.kicad_pcb /work/drc-before.json /work/drc-after.json > /work/compare.json
python3 -B /work/pad_groups.py /tmp/verify/before/phy-joint.kicad_pcb /tmp/verify/after/phy-joint.kicad_pcb > /work/board-groups.json
python3 -B /work/compare_usb.py
python3 -B /work/pad_groups.py /work/board-usb-before.kicad_pcb /work/board-usb-after.kicad_pcb > /work/usb-groups.json
python3 -B /work/summarize.py > /work/native-verification.json
