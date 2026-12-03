#!/bin/sh
# Rosenpass responder for the benchmark peer; runs inside the wg-peer container.
#   pq-server.sh keys             generate the server key pair once (public: /run/pq/server.pk)
#   pq-server.sh run GATEWAY_WG   strict mode for that WireGuard peer, then exchange keys
# /run/pq/rosenpass (static build) and /run/pq/gateway.pk (from the Phoenix API)
# are copied in with docker cp. Secrets stay in /run/pq; nothing is printed.
set -eu
umask 077
dir=/run/pq
test -x "$dir/rosenpass"
case "${1:-}" in
keys)
    test "$#" -eq 1
    [ -s "$dir/server.sk" ] || "$dir/rosenpass" gen-keys --secret-key "$dir/server.sk" --public-key "$dir/server.pk"
    test "$(wc -c <"$dir/server.pk")" -eq 524160
    ;;
run)
    test "$#" -eq 2
    test -s "$dir/server.sk"
    test "$(wc -c <"$dir/gateway.pk")" -eq 524160
    # Random PSK first: plain WireGuard (no Rosenpass key) can no longer
    # complete a handshake with this peer, from either side.
    wg genpsk | wg set benchwg peer "$2" allowed-ips 10.77.51.2/32 preshared-key /dev/stdin
    cat >"$dir/server.toml" <<EOF
public_key = "$dir/server.pk"
secret_key = "$dir/server.sk"
listen = ["0.0.0.0:9999"]
verbosity = "Quiet"

[[peers]]
public_key = "$dir/gateway.pk"
device = "benchwg"
peer = "$2"
EOF
    exec "$dir/rosenpass" exchange-config "$dir/server.toml"
    ;;
*)
    echo "usage: pq-server.sh keys | run GATEWAY_WIREGUARD_PUBLIC_KEY" >&2
    exit 2
    ;;
esac
