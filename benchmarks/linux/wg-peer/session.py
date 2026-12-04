"""ROCK-only supervisor for a bounded, reversible local benchmark session."""
import json
import os
import shutil
import ssl
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

base = Path("/run/phoenix-bench-wg")
vault = Path("/var/lib/phoenix/vpn-private.json")
signal_dir = Path(sys.argv[1])
peer = sys.argv[2]  # "-": read signal_dir/peer-wireguard.pub after the start signal
options = [o for o in sys.argv[3:] if not o.startswith("--endpoint=")]
assert set(options) <= {"--check", "--pq"}, options
# IPv4 of the wg-peer container's published ports (the Mac on the bench LAN).
endpoint = next((o.split("=", 1)[1] for o in sys.argv[3:] if o.startswith("--endpoint=")), "192.168.8.124")
# Strict post-quantum check (Rosenpass on the wg-peer container, pq-server.sh).
# Public keys only cross the signal directory: the gateway's Rosenpass and
# WireGuard keys are written there, the server's Rosenpass key is read from
# there. It may start blocked as well as direct, leaves the access point as
# it is and returns to the starting mode.
pq = "--pq" in options
origin = "https://127.0.0.1:8443"
tls = ssl.create_default_context(cafile="/etc/phoenix/admin-cert.pem")
token = Path("/var/lib/phoenix/admin-token").read_text().strip()


def request(path, data=None, kind="application/json"):
    req = urllib.request.Request(origin + "/api/v1/" + path, data=data,
                                 headers={"Authorization": "Bearer " + token, "Origin": origin,
                                          "Content-Type": kind})
    return urllib.request.urlopen(req, context=tls, timeout=8)


def api(path, body=None):
    with request(path, None if body is None else json.dumps(body).encode()) as response:
        return json.load(response)


def wait_for(check, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return
        time.sleep(2)
    raise TimeoutError("benchmark session deadline")


if Path("/proc/device-tree/model").read_bytes().rstrip(b"\0") != b"Radxa ROCK 4C+":
    raise SystemExit("unexpected board")
was_direct = bool(api("status").get("direct"))
# A VPN left on (`resume`, release 0.6.1+) comes back by itself once the
# original vault is restored and the service restarts at the end.
was_on = bool(api("vpn").get("resume"))
if not was_direct and not (pq and (was_on or api("vpn").get("state") == "blocked")):
    raise SystemExit("expected direct mode" + (" or blocked or VPN on" if pq else ""))
if pq and not api("capabilities").get("pq_rosenpass"):
    raise SystemExit("release without Rosenpass")
if "--check" in options:
    print("ready")
    sys.exit()
if pq:
    def publish(name, data):
        # The signal directory belongs to the unprivileged user: never follow
        # or reuse an entry there, rename over it instead.
        stage = signal_dir / ("." + name)
        fd = os.open(stage, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(stage, signal_dir / name)
    with request("vpn/pq/public-key") as response:
        publish("gateway-rosenpass.pk", response.read())
    publish("gateway-wireguard.pub", subprocess.run(["wg", "pubkey"], input=(base / "client.key").read_bytes(),
                                                    capture_output=True, check=True).stdout)
    print("public keys in", signal_dir, flush=True)
os.umask(0o077)
wait_for(lambda: (signal_dir / "start").exists(), 5400)
if peer == "-":
    peer = (signal_dir / "peer-wireguard.pub").read_text().strip()
if bool(api("status").get("direct")) != was_direct:
    raise SystemExit("mode changed before the run")
# Keep the original profile across a loss of power. Link the synced staging
# file without replacing any snapshot left by an interrupted benchmark.
backup = vault.with_name("vpn-private.pre-benchmark.json")
if backup.exists():
    raise SystemExit("previous backup present")
import tempfile
with tempfile.NamedTemporaryFile(dir=vault.parent, prefix=".bench-backup-") as stage:
    with vault.open("rb") as original:
        shutil.copyfileobj(original, stage)
    stage.flush()
    os.fsync(stage.fileno())
    os.link(stage.name, backup)
    directory = os.open(vault.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
try:
    private = (base / "client.key").read_text().strip()
    profile = (f"[Interface]\nAddress=10.77.51.2/32\nPrivateKey={private}\nDNS=10.77.51.1\n"
               f"[Peer]\nPublicKey={peer}\nEndpoint={endpoint}:51873\n"
               "AllowedIPs=0.0.0.0/0\nPersistentKeepalive=5\n")
    body = {"action": "wireguard", "profile": profile}
    if pq:
        with request("vpn/pq/peer-key", (signal_dir / "server-rosenpass.pk").read_bytes(), "application/octet-stream"):
            pass
        body["pq"] = {"endpoint": f"{endpoint}:9999"}
    api("vpn", body)
    wait_for(lambda: api("status").get("vpn_up"), 90)
    if pq:
        # The handshake itself needs the Rosenpass key; confirm it was exchanged.
        wait_for(lambda: (api("vpn").get("pq") or {}).get("state") == "exchanged", 30)
        print("post-quantum key exchanged", flush=True)
        # State log for the checks run from the Mac (no keys in it).
        while not (signal_dir / "done").exists():
            vpn = api("vpn")
            print(json.dumps({"t": round(time.time()), "vpn_up": api("status").get("vpn_up"), "state": vpn.get("state"),
                              "error": vpn.get("error"), "pq": vpn.get("pq")}), flush=True)
            time.sleep(15)
    wait_for(lambda: (signal_dir / "done").exists(), 3900)
finally:
    # Reload the original private configuration into memory as well as on disk.
    subprocess.run(["systemctl", "stop", "phoenix", "phoenix-control"], check=True)
    shutil.copy2(backup, vault.with_suffix(".restore"))
    os.replace(vault.with_suffix(".restore"), vault)
    subprocess.run(["systemctl", "start", "phoenix"], check=True)
    wait_for(lambda: Path("/run/phoenix/ap/control/wlan0").exists(), 30)
    if not pq:
        # Benchmark radio settings (5 GHz, channel 36, 80 MHz).
        pid = subprocess.check_output(["pgrep", "-x", "hostapd"], text=True).strip()
        ctl = ["nsenter", "-t", pid, "-m", "--", "hostapd_cli", "-p", "/run/phoenix/ap/control", "-i", "wlan0"]
        for args in [["disable"], ["set","hw_mode","a"], ["set","channel","36"], ["set","ieee80211n","1"],
                     ["set","ieee80211ac","1"], ["set","ht_capab","[HT40+]"], ["set","vht_oper_chwidth","1"],
                     ["set","vht_oper_centr_freq_seg0_idx","42"], ["enable"]]:
            subprocess.run(ctl + args, check=True)
    def answering():
        try:
            return api("status") is not None
        except OSError:
            return False
    wait_for(answering, 30)
    if was_direct:
        api("vpn", {"action": "direct"})
        wait_for(lambda: api("status").get("direct"), 30)
    backup.unlink()
    if was_on and not was_direct:
        try:
            wait_for(lambda: api("status").get("vpn_up"), 90)
            ending = "VPN resumed"
        except TimeoutError:
            ending = "VPN not resumed within 90 s (still retrying, traffic blocked)"
    else:
        ending = "direct mode" if was_direct else "traffic blocked"
    print("original profile restored, " + ending, flush=True)
