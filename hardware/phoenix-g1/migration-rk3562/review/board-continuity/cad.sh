#!/usr/bin/env bash
# The ARM64 server's installed KiCad uses an isolated Debian runtime.
set -euo pipefail
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
w=$(realpath "${1:?scratch}")
shift
exec unshare -Urmpf bash -eu -c '
    root=$1
    w=$2
    shift 2
    mount --make-rprivate /
    mount --rbind /dev "$root/dev"
    mount -t proc proc "$root/proc"
    mount --bind "$w/tmp" "$root/tmp"
    mount --bind "$w" "$root/work"
    exec chroot "$root" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin TMPDIR=/tmp KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints "$@"
' _ "$root" "$w" "$@"
