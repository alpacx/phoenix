#!/bin/sh
# Checks that need systemd as PID 1: the #[ignore] `systemd_*` tests (the
# sandboxed transient Rosenpass unit of pq.rs, with the real daemon).
#
# Runs in a disposable phoenix-linux-test:local container booted with
# systemd. --privileged is needed for systemd itself and applies only inside
# the Docker VM's container; no host networking, never a target.
#   tools/rosenpass-build.sh && tools/rust-systemd-tests.sh
set -eu
root="${PHOENIX_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
image=phoenix-linux-test:local
rosenpass=platforms/linux/rust/target/rosenpass/rosenpass
[ -x "$root/$rosenpass" ] || { echo "Missing $rosenpass: run tools/rosenpass-build.sh" >&2; exit 1; }

executable=$("$root/tools/rust-linux.sh" test --lib --no-run --message-format=json \
    | grep -o '"executable":"[^"]*/phoenix_linux-[0-9a-f]*"' | tail -1 | cut -d'"' -f4)
[ -n "$executable" ] || { echo "Rust test executable not found" >&2; exit 1; }
if ! docker image inspect "$image" >/dev/null 2>&1; then
    docker build -q -t "$image" -f "$root/platforms/linux/tests/integration/Dockerfile" "$root/platforms/linux/tests/integration"
fi
name=phoenix-systemd-$$
docker run -d --name "$name" --privileged --cgroupns=private --tmpfs /run --tmpfs /run/lock \
    --mount type=bind,source="$root",target=/workspace,readonly -w /workspace \
    "$image" /lib/systemd/systemd >/dev/null
trap 'docker rm -f "$name" >/dev/null' EXIT
docker exec "$name" sh -c 'for i in $(seq 1 60); do state=$(systemctl is-system-running 2>/dev/null || true); case $state in running|degraded) exit 0;; esac; sleep 1; done; exit 1'
# The test runs as the worker does: same paths and sandbox as
# platforms/linux/deploy/phoenix-control.service (bounded capabilities,
# NoNewPrivileges, read-only system), so systemd-run is checked from there.
docker exec "$name" sh -c 'umask 077; mkdir -p /var/lib/phoenix /run/phoenix'
status=0
docker exec "$name" systemd-run --quiet --wait --pipe --collect --unit phoenix-pqtest-worker.service \
    -p WorkingDirectory=/workspace -p UMask=0077 -p NoNewPrivileges=yes -p PrivateTmp=yes \
    -p ProtectHome=yes -p ProtectSystem=strict -p "ReadWritePaths=/var/lib/phoenix /run/phoenix" \
    -p ProtectKernelModules=yes -p ProtectControlGroups=yes \
    -p "RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6 AF_NETLINK AF_PACKET" \
    -p "CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW CAP_NET_BIND_SERVICE" \
    -E PHOENIX_TEST_ROSENPASS="/workspace/$rosenpass" -E PHOENIX_TEST_STATE=/var/lib/phoenix/pqtest \
    -E PHOENIX_TEST_RUN=/run/phoenix/rosenpass/unit \
    "$executable" --ignored --test-threads=1 systemd_ || status=$?
if [ "$status" -ne 0 ]; then
    docker exec "$name" journalctl --no-pager -n 40 -u phoenix-pq.service -u phoenix-pqtest-worker.service || true
    exit "$status"
fi
echo "RUST SYSTEMD TESTS PASS"
