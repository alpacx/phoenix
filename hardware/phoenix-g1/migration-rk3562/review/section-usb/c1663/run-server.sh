#!/usr/bin/env bash
# From the repository root on the ARM64 server with its installed KiCad rootfs.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")" && pwd)
scratch=$(mktemp -d "${TMPDIR:-/tmp}/c1663-replay.XXXXXX")
mkdir "$scratch/bin" "$scratch/runtime-tmp"
export C1663_TMP="$scratch" C1663_KIT="$kit"
export C1663_ROOTFS="${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}"
test -x "$C1663_ROOTFS/usr/bin/kicad-cli"
cat > "$scratch/bin/bridge" <<'BRIDGE'
#!/usr/bin/env bash
set -euo pipefail
workdirs=("$C1663_TMP"/phoenix-section-usb.*)
[[ ${#workdirs[@]} == 1 && -d ${workdirs[0]} ]]
w=${workdirs[0]}
tool=${0##*/}
args=()
for arg in "$@"; do
    if [[ $arg == "$w/fresh.json" ]]; then
        python3 - "$w" <<'PY'
from pathlib import Path
import sys
w=Path(sys.argv[1])
selector='hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector'
for table in (w/'fp-lib-table',w/selector/'fp-lib-table'):
    table.write_text(table.read_text().replace(str(w)+'/','/work/'))
PY
    fi
    if [[ $arg == "$C1663_KIT/../replay.py" || $arg == "${C1663_KIT%/*}/replay.py" ]]; then
        cp "$arg" "$w/replay.py"
        args+=(/work/replay.py)
    else
        args+=("${arg/#"$w"/\/work}")
    fi
done
if [[ $tool == kicad-python ]]; then tool=python3; fi
exec unshare -Urmpf bash -c '
 set -eu
 root=$1
 workdir=$2
 tempdir=$3
 tool=$4
 shift 4
 mount --make-rprivate /
 mount --rbind /dev "$root/dev"
 mount -t proc proc "$root/proc"
 mount --bind "$workdir" "$root/work"
 mount --bind "$tempdir" "$root/tmp"
 exec chroot "$root" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints "/usr/bin/$tool" "$@"
' _ "$C1663_ROOTFS" "$w" "$C1663_TMP/runtime-tmp" "$tool" "${args[@]}"
BRIDGE
chmod 700 "$scratch/bin/bridge"
ln -s bridge "$scratch/bin/kicad-cli"
ln -s bridge "$scratch/bin/kicad-python"
export PATH="$scratch/bin:$PATH" KICAD_PYTHON="$scratch/bin/kicad-python"
bash "$kit/../replay.sh" "$scratch"
workdirs=("$scratch"/phoenix-section-usb.*)
CAD_MOUNT=/work KICAD_CLI="$scratch/bin/kicad-cli" bash "$kit/run.sh" "${workdirs[0]}"
printf '%s\n' "${workdirs[0]}/summary.json"
