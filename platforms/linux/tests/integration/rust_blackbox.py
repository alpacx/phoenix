"""Black-box test of the Rust services in disposable Docker containers.

Starts `phoenix control` (root) and `phoenix frontend` (phoenix-web) exactly as
the systemd units do, drives them only through HTTPS, checks real packets
(blocked, direct NAT, ordered deny, inbound forwarding with default deny and
source restriction, WireGuard tunnel with a real handshake, resumed after a
worker restart while left on, tunnel loss without direct fallback, disconnect
remembered across a restart, imported wg-quick profiles: IPv6 parts and
PostUp ignored, PresharedKey, rejection codes, split AllowedIPs without direct
fallback and DNS warning; multiple peers: a failover group whose dead first
member is replaced by a live alternate, and a second site peer used together
with the exit; strict post-quantum WireGuard with the real Rosenpass daemon on
both sides when tools/rosenpass-build.sh has run; the gateway as a WireGuard
server for a remote device: LAN access, exit per mode, restart, per-device
post-quantum) and reports RSS. With --soak SECONDS it
then cycles connect/loss/reconnect/disconnect/direct through the API and
checks that the worker's RSS and file descriptors stay flat. Never uses host
networking; removes only its own resources.

The gateway needs NET_ADMIN and SYS_ADMIN *inside its own namespaces*: the
latter only to fake /proc/device-tree/model (tmpfs on /sys/firmware) and to
remount /proc/sys writable so the worker can toggle ip_forward.

Usage (repo root): tools/rust-linux.sh build --release &&
    python3 platforms/linux/tests/integration/rust_blackbox.py [--soak SECONDS] [--keep]
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[4]
BINARY = ROOT / 'platforms/linux/rust/target/release/phoenix'
ROSENPASS = 'platforms/linux/rust/target/rosenpass/rosenpass'
IMAGE = 'phoenix-linux-test:local'
MODEL = 'Phoenix Blackbox Test'
prefix = 'phoenix-rust-' + uuid.uuid4().hex[:8]
networks, containers = [], []


def docker(*args, data=None, check=True, timeout=60):
    return subprocess.run(['docker', *args], input=data, text=True, capture_output=True, check=check, timeout=timeout)


def execute(container, *args, data=None, check=True, timeout=60):
    result = docker('exec', '-i', container, *args, data=data, check=False, timeout=timeout)
    if check and result.returncode:
        raise AssertionError(f'{args}: {result.stderr.strip()}')
    return result


def sh(container, script, check=True):
    return execute(container, 'sh', '-ec', script, check=check)


def reachable(client, url):
    return execute(client, 'curl', '--noproxy', '*', '--connect-timeout', '2', '--max-time', '3', '-fsS', url, check=False).returncode == 0


class Api:
    def __init__(self, gateway, token):
        self.gateway, self.token, self.cookie = gateway, token, ''

    def __call__(self, method, path, body=None, bearer=True, origin=True, expect=None):
        argv = ['curl', '-sk', '--noproxy', '*', '--max-time', '20', '-o', '/dev/stdout', '-w', '\n%{http_code}',
                '-X', method, '-D', '/tmp/headers']
        if bearer:
            argv += ['-H', 'Authorization: Bearer ' + self.token]
        if self.cookie and not bearer:
            argv += ['-H', 'Cookie: __Host-phoenix=' + self.cookie]
        if origin and method == 'POST':
            argv += ['-H', 'Origin: https://127.0.0.1:8443']
        if body is not None:
            argv += ['-H', 'Content-Type: application/json', '--data-binary', '@-']
        result = execute(self.gateway, *argv, 'https://127.0.0.1:8443' + path,
                         data=None if body is None else json.dumps(body))
        text, _, code = result.stdout.rpartition('\n')
        headers = execute(self.gateway, 'cat', '/tmp/headers').stdout
        for line in headers.splitlines():
            if line.lower().startswith('set-cookie: __host-phoenix='):
                self.cookie = line.split('=', 1)[1].split(';', 1)[0]
        value = json.loads(text) if text.strip().startswith(('{', '[')) else text
        if expect is not None and int(code) != expect:
            raise AssertionError(f'{method} {path}: HTTP {code} {value}')
        return int(code), value


def wait_for(predicate, timeout, message):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.5)
    raise AssertionError(message)


def rss(container, role):
    """RSS of the service started by start() (PID recorded at launch)."""
    status = execute(container, 'sh', '-c', f'cat /proc/$(cat /tmp/{role}.pid)/status').stdout
    fields = dict(line.split(':', 1) for line in status.splitlines() if ':' in line)
    return {key: int(fields[key].split()[0]) for key in ('VmRSS', 'RssAnon', 'RssFile')}


def prepare_gateway(gateway, names):
    sh(gateway, f'''
mount -o remount,rw /proc/sys
mount -t tmpfs tmpfs /sys/firmware
mkdir -p /sys/firmware/devicetree/base
printf '{MODEL}\\0' > /sys/firmware/devicetree/base/model
id phoenix-web >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin phoenix-web
mkdir -p /opt/phoenix-releases/test/bin /etc/phoenix /var/lib/phoenix /run/phoenix /run/phoenix-control /run/creds
cp /mnt/phoenix /opt/phoenix-releases/test/bin/phoenix && chmod 0755 /opt/phoenix-releases/test/bin/phoenix
chmod 0700 /var/lib/phoenix /etc/phoenix && chgrp phoenix-web /run/phoenix-control && chmod 0750 /run/phoenix-control
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj /CN=Phoenix -addext subjectAltName=IP:127.0.0.1 \
  -addext basicConstraints=critical,CA:FALSE -keyout /etc/phoenix/admin-key.pem -out /etc/phoenix/admin-cert.pem 2>/dev/null
''')
    target = {'expected_model': MODEL, 'interfaces': names}
    if (ROOT / ROSENPASS).exists():
        # No systemd in these containers: the daemon runs as the worker's child.
        sh(gateway, f'install -m 0755 /workspace/{ROSENPASS} /opt/phoenix-releases/test/bin/rosenpass')
        target['rosenpass'] = {'binary': '/opt/phoenix-releases/test/bin/rosenpass', 'launcher': 'direct'}
    execute(gateway, 'sh', '-c', 'cat > /etc/phoenix/target.json && chmod 0600 /etc/phoenix/target.json', data=json.dumps(target))


def start(gateway, implementation='rust'):
    """Start worker (root) then frontend (phoenix-web) like the systemd units."""
    if implementation != 'rust':
        raise ValueError('only the Rust services exist')
    sh(gateway, 'rm -rf /var/lib/phoenix/* /run/phoenix-control/* && ip link delete phwg0 2>/dev/null || true')
    launch_worker(gateway)
    frontend = '/opt/phoenix-releases/test/bin/phoenix frontend'
    sh(gateway, f'''umask 077
for f in admin-token:/var/lib/phoenix/admin-token tls-key:/etc/phoenix/admin-key.pem tls-cert:/etc/phoenix/admin-cert.pem; do
  install -o phoenix-web -g phoenix-web -m 0400 "${{f#*:}}" "/run/creds/${{f%%:*}}"; done
nohup setpriv --reuid phoenix-web --regid phoenix-web --init-groups {frontend} \
  --token-file /run/creds/admin-token --tls-key /run/creds/tls-key --tls-cert /run/creds/tls-cert >/tmp/frontend.log 2>&1 &
echo $! > /tmp/frontend.pid
for i in $(seq 1 100); do curl -sk -o /dev/null https://127.0.0.1:8443/healthz && break; sleep 0.1; done
''')
    return Api(gateway, execute(gateway, 'cat', '/var/lib/phoenix/admin-token').stdout.strip())


def launch_worker(gateway):
    """The worker as phoenix-control.service runs it (root, Group=phoenix-web)."""
    sh(gateway, '''umask 077
# Group=phoenix-web as in phoenix-control.service: the socket must be group-accessible.
nohup setpriv --regid phoenix-web --clear-groups /opt/phoenix-releases/test/bin/phoenix control --state-dir /var/lib/phoenix \
  --target-config /etc/phoenix/target.json --worker-socket /run/phoenix-control/control.sock >>/tmp/worker.log 2>&1 &
echo $! > /tmp/worker.pid
for i in $(seq 1 100); do [ -S /run/phoenix-control/control.sock ] && break; sleep 0.1; done
[ -S /run/phoenix-control/control.sock ] || { cat /tmp/worker.log; exit 1; }
''')


def restart_worker(gateway):
    """Worker restart on its saved state; the frontend keeps running."""
    sh(gateway, '''pid=$(cat /tmp/worker.pid); kill -TERM "$pid"
for i in $(seq 1 100); do [ -d /proc/$pid ] || break; sleep 0.1; done
[ ! -d /proc/$pid ] || { echo "worker did not stop"; exit 1; }
rm -f /run/phoenix-control/control.sock''')
    launch_worker(gateway)


def stop(gateway):
    sh(gateway, '''for role in frontend worker; do
  pid=$(cat /tmp/$role.pid); kill -TERM "$pid" 2>/dev/null || true
  for i in $(seq 1 100); do [ -d /proc/$pid ] || break; sleep 0.1; done
  [ ! -d /proc/$pid ] || { echo "$role did not stop"; exit 1; }
done''')


def wireguard_peer(gateway, peer, psk=None):
    """Fresh WireGuard peer `wgtest` (10.77.0.1) on the peer; returns (profile, gateway private key)."""
    private_peer = execute(peer, 'wg', 'genkey').stdout.strip()
    public_peer = execute(peer, 'wg', 'pubkey', data=private_peer).stdout.strip()
    private_gateway = execute(gateway, 'wg', 'genkey').stdout.strip()
    public_gateway = execute(gateway, 'wg', 'pubkey', data=private_gateway).stdout.strip()
    sh(peer, 'ip link delete wgtest 2>/dev/null || true')
    execute(peer, 'ip', 'link', 'add', 'wgtest', 'type', 'wireguard')
    shared = f'PresharedKey={psk}\n' if psk else ''
    execute(peer, 'wg', 'setconf', 'wgtest', '/dev/stdin', data=f'[Interface]\nPrivateKey={private_peer}\nListenPort=51820\n[Peer]\nPublicKey={public_gateway}\n{shared}AllowedIPs=10.77.0.2/32\n')
    execute(peer, 'ip', 'address', 'add', '10.77.0.1/24', 'dev', 'wgtest')
    execute(peer, 'ip', 'link', 'set', 'wgtest', 'up')
    profile = f'[Interface]\nPrivateKey={private_gateway}\nAddress=10.77.0.2/32\nDNS=10.77.0.1\n[Peer]\nPublicKey={public_peer}\nEndpoint=192.0.2.20:51820\nAllowedIPs=0.0.0.0/0\nPersistentKeepalive=1\n'
    return profile, private_gateway


def vpn_state(api):
    return api('GET', '/api/v1/vpn')[1]['state']


def lose_tunnel(gateway, peer):
    """Tunnel loss with the peer unreachable, so a retry cannot carry traffic either."""
    sh(peer, 'ip link set wgtest down')
    execute(gateway, 'ip', 'link', 'delete', 'phwg0')


def scenario(gateway, client, peer, api, names, full, peer2=None):
    code, health = api('GET', '/healthz', bearer=False)
    assert code == 200 and health['ready'] is True, health
    code, auth = api('GET', '/api/v1/auth/status', bearer=False, expect=200)
    assert auth == {'password_login': True, 'authenticated': False, 'must_change': False}, auth
    api('POST', '/api/v1/auth/login', {'password': 'wrong-password'}, bearer=False, expect=401)
    code, login = api('POST', '/api/v1/auth/login', {'password': 'phoenix'}, bearer=False, expect=200)
    assert login['must_change'] is True and api.cookie
    api('GET', '/api/v1/status', bearer=False, expect=401)
    api('POST', '/api/v1/auth/password', {'current_password': 'phoenix', 'new_password': 'blackbox-pass-1'}, bearer=False, expect=200)
    code, status = api('GET', '/api/v1/status', bearer=False, expect=200)
    assert status['firewall_enforced'] is True and status['direct'] is False, status
    api('GET', '/api/v1/status', bearer=False, origin=False, expect=200)
    api('POST', '/api/v1/vpn', {'action': 'direct'}, bearer=False, origin=False, expect=403)
    print('API: healthz, password login, forced change, session, origin check PASS')
    assert api('GET', '/api/v1/vpn', expect=200)[1]['state'] == 'blocked'
    assert not reachable(client, 'http://192.0.2.20:8000'), 'blocked mode forwarded traffic'
    api('POST', '/api/v1/vpn', {'action': 'direct'}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/vpn')[1]['state'] == 'direct', 10, 'direct mode not reached')
    assert reachable(client, 'http://192.0.2.20:8000'), 'direct NAT failed'
    print('Packets via API: initial block, direct NAT PASS')
    if not full:
        return
    policy = api('GET', '/api/v1/policy', expect=200)[1]
    deny = dict(policy, rules=[{'name': 'Deny HTTP', 'enabled': True, 'allow': False, 'ingress': 'ap', 'protocol': 6,
                                'source': '0.0.0.0/0', 'destination': '0.0.0.0/0', 'port_first': 8000, 'port_last': 8000}])
    saved = api('POST', '/api/v1/policy', deny, expect=200)[1]
    assert saved['revision'] == policy['revision'] + 1, saved
    api('POST', '/api/v1/policy', deny, expect=409)
    assert not reachable(client, 'http://192.0.2.20:8000'), 'ordered deny not enforced'
    allow = dict(saved, rules=[])
    api('POST', '/api/v1/policy', allow, expect=200)
    assert reachable(client, 'http://192.0.2.20:8000'), 'policy revert failed'
    print('Packets via API: policy revision, conflict, ordered deny PASS')
    current = api('GET', '/api/v1/policy', expect=200)[1]
    inbound = {'name': 'Inbound', 'enabled': True, 'vpn': False, 'protocol': 6, 'external_port': 8080,
               'internal_port': 9000, 'target': '192.168.9.20/32', 'source': '192.0.2.20/32'}
    saved = api('POST', '/api/v1/policy', dict(current, default_allow=False, forwards=[inbound]), expect=200)[1]
    assert reachable(peer, 'http://192.0.2.10:8080'), 'port forwarding with default deny failed'
    saved = api('POST', '/api/v1/policy', dict(saved, forwards=[dict(inbound, source='192.0.2.30/32')]), expect=200)[1]
    assert not reachable(peer, 'http://192.0.2.10:8080'), 'port forwarding source restriction failed'
    api('POST', '/api/v1/policy', dict(saved, default_allow=True, forwards=[]), expect=200)
    assert reachable(client, 'http://192.0.2.20:8000'), 'policy revert failed'
    print('Packets via API: inbound forwarding with default deny and source restriction PASS')
    profile, private_gateway = wireguard_peer(gateway, peer)
    api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': profile}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/vpn')[1]['state'] == 'connected', 20, 'WireGuard not connected')
    assert reachable(client, 'http://10.77.0.1:8000'), 'tunnel traffic failed'
    vpn = api('GET', '/api/v1/vpn', expect=200)[1]
    assert vpn['provider'] == 'wireguard' and vpn['endpoint'] == '192.0.2.20:51820', vpn
    wait_for(lambda: api('GET', '/api/v1/vpn/history')[1]['entries'], 5, 'history not recorded')
    assert 'PrivateKey' not in json.dumps(vpn) and private_gateway not in json.dumps(api('GET', '/api/v1/status')[1])
    print('Packets via API: WireGuard tunnel, real handshake, history, no key exposure PASS')
    # Restart (update, reboot) with the VPN left on: the saved tunnel comes back.
    assert vpn['resume'] is True, vpn
    restart_worker(gateway)
    assert vpn_state(api) != 'direct'
    wait_for(lambda: vpn_state(api) == 'connected', 30, 'VPN left on not resumed after a worker restart')
    assert reachable(client, 'http://10.77.0.1:8000'), 'tunnel traffic failed after the resume'
    print('Packets via API: VPN left on resumes after a worker restart PASS')
    lose_tunnel(gateway, peer)
    wait_for(lambda: vpn_state(api) != 'connected', 10, 'tunnel loss not detected')
    for _ in range(3):
        assert not reachable(client, 'http://192.0.2.20:8000'), 'tunnel loss fell back to direct'
        assert vpn_state(api) != 'direct'
    ruleset = execute(gateway, 'nft', 'list', 'table', 'inet', 'phoenix').stdout
    uplink_nat = [line for line in ruleset.splitlines() if f'oifname "{names["uplink"]}"' in line and 'masquerade' in line]
    assert not uplink_nat, uplink_nat
    sh(peer, 'ip link set wgtest up')
    print('Packets via API: tunnel loss blocks without direct fallback PASS')
    api('POST', '/api/v1/vpn', {'action': 'disconnect'}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/vpn')[1]['state'] == 'blocked', 10, 'disconnect did not block')
    assert not reachable(client, 'http://192.0.2.20:8000'), 'disconnect left forwarding open'
    assert not reachable(client, 'http://10.77.0.1:8000'), 'disconnect left tunnel open'
    print('Packets via API: disconnect blocks without direct fallback PASS')
    restart_worker(gateway)
    time.sleep(3)
    vpn = api('GET', '/api/v1/vpn', expect=200)[1]
    assert vpn['state'] == 'blocked' and vpn['resume'] is False, vpn
    assert not reachable(client, 'http://10.77.0.1:8000'), 'disconnected VPN resumed after a worker restart'
    assert not reachable(client, 'http://192.0.2.20:8000'), 'forwarding open after a worker restart'
    print('Packets via API: disconnect remembered across a worker restart PASS')
    imported_profiles(gateway, client, peer, api)
    if peer2:
        multiple_peers(gateway, client, peer, peer2, api)
    if (ROOT / ROSENPASS).exists():
        post_quantum(gateway, client, peer, api)
    else:
        print('Post-quantum: SKIPPED (run tools/rosenpass-build.sh first)')
    if peer2:
        remote_access(gateway, client, peer, peer2, api)


def rosenpass_pids(container):
    """PIDs of `rosenpass exchange-config` processes (no procps in the image)."""
    script = ('for p in /proc/[0-9]*; do tr "\\0" " " < $p/cmdline 2>/dev/null | grep -q "^/[^ ]*/rosenpass exchange-config " '
              '&& echo ${p#/proc/}; done; true')
    return execute(container, 'sh', '-c', script).stdout.split()


def copy_file(source, target):
    """docker cp between containers through a private local directory."""
    with tempfile.TemporaryDirectory() as local:
        docker('cp', source, local + '/file')
        docker('cp', local + '/file', target)


def post_quantum(gateway, client, peer, api):
    """Strict post-quantum mode: the tunnel exists only with a Rosenpass key."""
    capabilities = api('GET', '/api/v1/capabilities', expect=200)[1]
    assert capabilities['pq_rosenpass'] is True, capabilities
    profile, private_gateway = wireguard_peer(gateway, peer)
    public_gateway = execute(gateway, 'wg', 'pubkey', data=private_gateway).stdout.strip()
    pq = {'endpoint': '192.0.2.20:9999'}
    code, body = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': profile, 'pq': pq})
    assert (code, body) == (400, {'error': 'pq_peer_key_missing'}), (code, body)
    static = profile.replace('[Peer]\n', '[Peer]\nPresharedKey=' + execute(gateway, 'wg', 'genpsk').stdout.strip() + '\n')
    code, body = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': static, 'pq': pq})
    assert (code, body) == (400, {'error': 'pq_peer_key_missing'}) or body == {'error': 'pq_static_psk_unsupported'}, (code, body)
    curl = ['curl', '-sk', '--noproxy', '*', '--max-time', '20', '-H', 'Authorization: Bearer ' + api.token]
    upload = curl + ['-o', '/dev/null', '-w', '%{http_code}', '-H', 'Origin: https://127.0.0.1:8443',
                     '-H', 'Content-Type: application/octet-stream', '--data-binary']
    sh(gateway, 'head -c 1000 /dev/zero > /tmp/short.pk')
    assert execute(gateway, *upload, '@/tmp/short.pk', 'https://127.0.0.1:8443/api/v1/vpn/pq/peer-key').stdout == '400'
    # Key exchange of public keys: the gateway's via the API, the server's uploaded.
    execute(gateway, *curl, '-o', '/tmp/gateway.pk', '-D', '/tmp/pk-headers', 'https://127.0.0.1:8443/api/v1/vpn/pq/public-key')
    assert execute(gateway, 'stat', '-c', '%s', '/tmp/gateway.pk').stdout.strip() == '524160'
    assert 'attachment; filename="phoenix-rosenpass.pk"' in execute(gateway, 'cat', '/tmp/pk-headers').stdout
    sh(peer, f'mkdir -p /tmp/rp && /workspace/{ROSENPASS} gen-keys --secret-key /tmp/rp/sk --public-key /tmp/rp/pk')
    copy_file(f'{gateway}:/tmp/gateway.pk', f'{peer}:/tmp/rp/gateway.pk')
    copy_file(f'{peer}:/tmp/rp/pk', f'{gateway}:/tmp/server.pk')
    assert execute(gateway, *upload, '@/tmp/server.pk', 'https://127.0.0.1:8443/api/v1/vpn/pq/peer-key').stdout == '200'
    code, body = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': static, 'pq': pq})
    assert (code, body) == (400, {'error': 'pq_static_psk_unsupported'}), (code, body)
    print('Post-quantum: capability, key upload/download, rejection codes PASS')
    # Server WireGuard without Rosenpass yet: strict mode never handshakes.
    api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': profile, 'pq': pq}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/vpn')[1]['pq']['state'] == 'waiting', 10, 'Rosenpass not started')
    time.sleep(8)
    status = api('GET', '/api/v1/vpn')[1]
    assert status['state'] == 'connecting' and status['pq']['exchanges'] == 0, status
    assert execute(gateway, 'wg', 'show', 'phwg0', 'latest-handshakes').stdout.split()[1] == '0', 'handshake without a Rosenpass key'
    assert not reachable(client, 'http://10.77.0.1:8000'), 'traffic without a post-quantum key'
    print('Post-quantum: no handshake and no traffic before a Rosenpass key (strict) PASS')
    # Rosenpass on the server, feeding its WireGuard peer.
    execute(peer, 'sh', '-c', 'cat > /tmp/rp/server.toml', data=(
        'public_key = "/tmp/rp/pk"\nsecret_key = "/tmp/rp/sk"\nlisten = ["0.0.0.0:9999"]\nverbosity = "Quiet"\n\n'
        f'[[peers]]\npublic_key = "/tmp/rp/gateway.pk"\ndevice = "wgtest"\npeer = "{public_gateway}"\n'))
    docker('exec', '-d', peer, 'sh', '-c', f'exec /workspace/{ROSENPASS} exchange-config /tmp/rp/server.toml >/tmp/rp/log 2>&1')
    wait_for(lambda: vpn_state(api) == 'connected', 40, 'strict PQ tunnel not connected after the Rosenpass exchange')
    status = api('GET', '/api/v1/vpn')[1]
    assert status['pq']['state'] == 'exchanged' and status['pq']['exchanges'] >= 1, status
    fingerprint = api('GET', '/api/v1/vpn')[1]['pq']['gateway_key_fingerprint']
    assert fingerprint and len(fingerprint) == 16, status
    assert reachable(client, 'http://10.77.0.1:8000'), 'strict PQ tunnel traffic failed'
    gateway_psk = execute(gateway, 'wg', 'show', 'phwg0', 'preshared-keys').stdout.split()[1]
    server_psk = execute(peer, 'wg', 'show', 'wgtest', 'preshared-keys').stdout.split()[1]
    assert gateway_psk == server_psk and gateway_psk != '(none)', 'peers hold different preshared keys'
    text = json.dumps(status)
    assert gateway_psk not in text and private_gateway not in text, 'secret in the API'
    print('Post-quantum: Rosenpass exchange, same PSK on both ends, tunnel traffic PASS')
    # Daemon loss on the gateway: blocked, then a fresh session reconnects.
    pids = rosenpass_pids(gateway)
    assert len(pids) == 1, pids
    sh(gateway, 'kill ' + pids[0])
    wait_for(lambda: api('GET', '/api/v1/vpn')[1]['error'] == 'pq_daemon_stopped', 10, 'daemon loss not reported')
    assert not reachable(client, 'http://10.77.0.1:8000'), 'traffic while the Rosenpass daemon was down'
    wait_for(lambda: vpn_state(api) == 'connected', 60, 'no reconnect after the daemon loss')
    assert reachable(client, 'http://10.77.0.1:8000'), 'traffic after reconnect failed'
    print('Post-quantum: daemon loss blocks, reconnect with a new exchange PASS')
    api('POST', '/api/v1/vpn', {'action': 'disconnect'}, expect=202)
    wait_for(lambda: vpn_state(api) == 'blocked', 10, 'disconnect did not block')
    assert api('GET', '/api/v1/vpn')[1]['pq']['state'] == 'stopped'
    assert rosenpass_pids(gateway) == [], 'daemon left running'
    print('Post-quantum: disconnect stops the daemon PASS')
    # forget drops the server pairing but keeps the gateway's identity.
    api('POST', '/api/v1/vpn', {'action': 'forget'}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/vpn')[1].get('pq') is None, 10, 'forget kept the post-quantum settings')
    assert execute(gateway, 'ls', '/var/lib/phoenix/pq').stdout.split() == ['self.pk', 'self.sk'], 'forget must drop only the server key'
    status, body = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': profile, 'pq': pq})
    assert status == 400 and body['error'] == 'pq_peer_key_missing', (status, body)
    for pid in rosenpass_pids(peer):
        sh(peer, 'kill ' + pid)
    print('Post-quantum: forget removes the server key, keeps the gateway key PASS')


def imported_profiles(gateway, client, peer, api):
    """Any wg-quick client profile: IPv4 parts used, hooks never executed."""
    psk = execute(peer, 'wg', 'genpsk').stdout.strip()
    _, private_gateway = wireguard_peer(gateway, peer, psk)
    public_peer = execute(peer, 'wg', 'show', 'wgtest', 'public-key').stdout.strip()
    sh(gateway, 'rm -f /tmp/phoenix-postup-marker /tmp/phoenix-postdown-marker')
    full = (f'\ufeff[Interface]\r\n# exported by a wg-quick tool\r\nprivatekey = {private_gateway}\r\n'
            'Address = 10.77.0.2/24, fd77::2/64\r\nAddress = 10.77.0.3/32\r\n'
            'DNS = 10.77.0.1, 9.9.9.9, 2001:db8::53, corp.example\r\nMTU = 1420\r\nListenPort = 51999\r\nTable = off\r\n'
            'PostUp = touch /tmp/phoenix-postup-marker\r\nPostDown = touch /tmp/phoenix-postdown-marker\r\n\r\n'
            f'[peer]\r\nPublicKey = {public_peer}\r\nPresharedKey = {psk}\r\n'
            'AllowedIPs = 0.0.0.0/1, 128.0.0.0/1, ::/0\r\nEndpoint = 192.0.2.20:51820\r\nPersistentKeepalive = 1\r\n')
    accepted = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': full}, expect=202)[1]
    expected = {'ignored_ipv6', 'extra_addresses', 'dns_search_ignored', 'ignored_hooks'}
    assert set(accepted.get('profile_notes', [])) == expected, accepted
    wait_for(lambda: vpn_state(api) == 'connected', 20, 'imported profile not connected')
    assert reachable(client, 'http://10.77.0.1:8000'), 'imported profile: tunnel traffic failed'
    vpn = api('GET', '/api/v1/vpn', expect=200)[1]
    assert set(vpn['profile_notes']) == expected and psk not in json.dumps(vpn), vpn
    assert execute(gateway, 'wg', 'show', 'phwg0', 'preshared-keys').stdout.split()[-1] != '(none)', 'PresharedKey not applied'
    assert execute(gateway, 'wg', 'show', 'phwg0', 'listen-port').stdout.strip() != '51999', 'ListenPort must be ignored'
    assert 'mtu 1420' in execute(gateway, 'ip', 'link', 'show', 'phwg0').stdout
    other = execute(peer, 'wg', 'pubkey', data=execute(peer, 'wg', 'genkey').stdout).stdout.strip()
    overlap = f'[Peer]\r\nPublicKey = {other}\r\nEndpoint = 192.0.2.21:51820\r\nAllowedIPs = 0.0.0.0/1, 10.0.0.0/8\r\n[peer]'
    for bad, code in [(full.replace('[peer]', overlap), 'allowed_ips_partial_overlap'),
                      (full.replace('192.0.2.20:51820', '[2001:db8::1]:51820'), 'ipv6_endpoint_unsupported'),
                      (full.replace('MTU = 1420', 'MTU = 9000'), 'invalid_number')]:
        assert api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': bad}, expect=400)[1] == {'error': code}
    assert vpn_state(api) == 'connected', 'a rejected import must not touch the active tunnel'
    print('Imported profile: BOM/CRLF/mixed case, IPv6 and DNS search ignored, PresharedKey, MTU, rejection codes PASS')
    split = (f'[Interface]\nPrivateKey = {private_gateway}\nAddress = 10.77.0.2/32\n[Peer]\nPublicKey = {public_peer}\n'
             f'PresharedKey = {psk}\nAllowedIPs = 10.77.0.0/24\nEndpoint = 192.0.2.20:51820\nPersistentKeepalive = 1\n')
    accepted = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': split}, expect=202)[1]
    assert set(accepted['profile_notes']) == {'split_allowed_ips', 'dns_fallback', 'dns_outside_allowed_ips'}, accepted
    assert accepted['profile_details'] == {'dns_outside_allowed_ips': ['1.1.1.1']}, accepted
    wait_for(lambda: vpn_state(api) == 'connected', 20, 'split profile not connected')
    assert reachable(client, 'http://10.77.0.1:8000'), 'split profile: in-range traffic failed'
    for _ in range(2):
        assert not reachable(client, 'http://192.0.2.20:8000'), 'split profile leaked out-of-range traffic outside the tunnel'
    print('Imported profile: split AllowedIPs, in-range through the tunnel, rest blocked (no direct fallback), DNS warning PASS')
    api('POST', '/api/v1/vpn', {'action': 'disconnect'}, expect=202)
    wait_for(lambda: vpn_state(api) == 'blocked', 10, 'disconnect did not block')
    sh(gateway, 'test ! -e /tmp/phoenix-postup-marker && test ! -e /tmp/phoenix-postdown-marker')
    print('Imported profile: PostUp/PostDown never executed PASS')


def wireguard_site(gateway, peer2, private_gateway):
    """Second WireGuard server `wgtest2` (10.88.0.1/24, port 51821) on peer2 for the same gateway key."""
    public_gateway = execute(gateway, 'wg', 'pubkey', data=private_gateway).stdout.strip()
    private_site = execute(peer2, 'wg', 'genkey').stdout.strip()
    sh(peer2, 'ip link delete wgtest2 2>/dev/null || true')
    execute(peer2, 'ip', 'link', 'add', 'wgtest2', 'type', 'wireguard')
    execute(peer2, 'wg', 'setconf', 'wgtest2', '/dev/stdin', data=f'[Interface]\nPrivateKey={private_site}\nListenPort=51821\n[Peer]\nPublicKey={public_gateway}\nAllowedIPs=10.77.0.2/32\n')
    execute(peer2, 'ip', 'address', 'add', '10.88.0.1/24', 'dev', 'wgtest2')
    execute(peer2, 'ip', 'link', 'set', 'wgtest2', 'up')
    execute(peer2, 'ip', 'route', 'replace', '10.77.0.2/32', 'dev', 'wgtest2')
    return execute(peer2, 'wg', 'pubkey', data=private_site).stdout.strip()


def multiple_peers(gateway, client, peer, peer2, api):
    """Failover group (identical AllowedIPs, one member at a time) and a site
    peer with its own AllowedIPs used together with the exit."""
    _, private_gateway = wireguard_peer(gateway, peer)
    public_peer = execute(peer, 'wg', 'show', 'wgtest', 'public-key').stdout.strip()
    dead = execute(peer, 'wg', 'pubkey', data=execute(peer, 'wg', 'genkey').stdout).stdout.strip()
    interface = f'[Interface]\nPrivateKey = {private_gateway}\nAddress = 10.77.0.2/32\nDNS = 10.77.0.1\n'
    live = f'[Peer]\nPublicKey = {public_peer}\nEndpoint = 192.0.2.20:51820\nAllowedIPs = 0.0.0.0/0\nPersistentKeepalive = 1\n'
    # Nothing listens on 51999: the first member never completes a handshake.
    failover = interface + f'[Peer]\nPublicKey = {dead}\nEndpoint = 192.0.2.20:51999\nAllowedIPs = 0.0.0.0/0, ::/0\nPersistentKeepalive = 1\n' + live
    started = time.monotonic()
    accepted = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': failover}, expect=202)[1]
    assert set(accepted['profile_notes']) == {'ignored_ipv6', 'multiple_peers'}, accepted
    assert accepted['profile_details'] == {'multiple_peers': {'peers': 2, 'groups': 1}}, accepted
    wait_for(lambda: vpn_state(api) == 'connecting', 10, 'failover profile not started')
    peers = api('GET', '/api/v1/vpn')[1]['peers']
    assert [(p['endpoint'], p['active'], p['connected']) for p in peers] == [('192.0.2.20:51999', True, False), ('192.0.2.20:51820', False, False)], peers
    assert private_gateway not in json.dumps(peers)
    def dead_in_use():
        return api('GET', '/api/v1/vpn')[1]['peers'][0]['active']
    deadline, probes = time.monotonic() + 60, 0
    while vpn_state(api) != 'connected':
        assert time.monotonic() < deadline, 'failover did not reach the live alternate'
        # 192.0.2.20 is also reachable through the live tunnel: only probe
        # while the dead member is in use before and after the request.
        if dead_in_use():
            leaked = reachable(client, 'http://192.0.2.20:8000')
            if dead_in_use():
                assert not leaked, 'traffic left the gateway while the exit member was dead'
                probes += 1
        time.sleep(1)
    assert probes >= 3, probes
    elapsed = time.monotonic() - started
    assert 30 <= elapsed <= 50, f'failover after {elapsed:.0f} s'
    assert reachable(client, 'http://10.77.0.1:8000'), 'failover: tunnel traffic failed'
    vpn = api('GET', '/api/v1/vpn', expect=200)[1]
    assert vpn['endpoint'] == '192.0.2.20:51820', vpn
    assert [(p['active'], p['connected']) for p in vpn['peers']] == [(False, False), (True, True)], vpn['peers']
    assert execute(gateway, 'wg', 'show', 'phwg0', 'peers').stdout.split() == [public_peer], 'alternates never coexist in wg'
    print(f'Multiple peers: dead exit member replaced by the live alternate after {elapsed:.0f} s, never direct PASS')

    public_site = wireguard_site(gateway, peer2, private_gateway)
    together = interface + live + f'[Peer]\nPublicKey = {public_site}\nEndpoint = 192.0.2.21:51821\nAllowedIPs = 10.88.0.0/24\nPersistentKeepalive = 1\n'
    accepted = api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': together}, expect=202)[1]
    assert accepted['profile_details'] == {'multiple_peers': {'peers': 2, 'groups': 2}}, accepted
    wait_for(lambda: vpn_state(api) == 'connected', 20, 'two-group profile not connected')
    wait_for(lambda: all(p['connected'] for p in api('GET', '/api/v1/vpn')[1]['peers']), 20, 'site peer without handshake')
    assert reachable(client, 'http://10.77.0.1:8000'), 'exit peer traffic failed'
    assert reachable(client, 'http://10.88.0.1:8000'), 'site peer traffic failed'
    assert sorted(execute(gateway, 'wg', 'show', 'phwg0', 'peers').stdout.split()) == sorted([public_peer, public_site])
    print('Multiple peers: exit 0.0.0.0/0 and site 10.88.0.0/24 used together PASS')
    api('POST', '/api/v1/vpn', {'action': 'disconnect'}, expect=202)
    wait_for(lambda: vpn_state(api) == 'blocked', 10, 'disconnect did not block')
    assert not reachable(client, 'http://10.88.0.1:8000'), 'disconnect left the site tunnel open'


def soak(gateway, client, peer, api, seconds):
    """Cycle the VPN state machine via the API; worker RSS/fds must stay flat."""
    profile, _ = wireguard_peer(gateway, peer)
    samples = []

    def sample(action):
        status = rss(gateway, 'worker')
        fds = int(execute(gateway, 'sh', '-c', 'ls /proc/$(cat /tmp/worker.pid)/fd | wc -l').stdout)
        samples.append({'action': action, 'rss_kib': status['VmRSS'], 'fds': fds})

    def request(action, state, body=None):
        api('POST', '/api/v1/vpn', dict(body or {}, action=action), expect=202)
        wait_for(lambda: vpn_state(api) == state, 20, f'soak: {action} did not reach {state}')

    started, cycles = time.monotonic(), 0
    while time.monotonic() - started < seconds:
        request('wireguard', 'connected', {'profile': profile})
        assert reachable(client, 'http://10.77.0.1:8000'), 'soak: tunnel traffic failed'
        sample('connect')
        lose_tunnel(gateway, peer)
        wait_for(lambda: vpn_state(api) != 'connected', 10, 'soak: loss not detected')
        assert not reachable(client, 'http://192.0.2.20:8000'), 'soak: loss fell back to direct'
        sample('loss')
        sh(peer, 'ip link set wgtest up')
        request('wireguard', 'connected', {'profile': profile})
        assert reachable(client, 'http://10.77.0.1:8000'), 'soak: reconnect failed'
        sample('reconnect')
        request('disconnect', 'blocked')
        assert not reachable(client, 'http://192.0.2.20:8000'), 'soak: disconnect left forwarding open'
        sample('disconnect')
        request('direct', 'direct')
        assert reachable(client, 'http://192.0.2.20:8000'), 'soak: direct NAT failed'
        sample('direct')
        request('disconnect', 'blocked')
        sample('disconnect')
        cycles += 1
        if cycles % 5 == 0:
            print(json.dumps({'soak_cycles': cycles, 'elapsed_seconds': round(time.monotonic() - started),
                              'rss_kib': samples[-1]['rss_kib'], 'fds': samples[-1]['fds']}), flush=True)
    warm = samples[len(samples) // 3:] if len(samples) >= 6 else samples
    report = {'elapsed_seconds': round(time.monotonic() - started), 'cycles': cycles, 'samples': len(samples),
              'rss_first_kib': samples[0]['rss_kib'],
              'rss_min_kib': min(x['rss_kib'] for x in warm), 'rss_max_kib': max(x['rss_kib'] for x in warm),
              'fds_min': min(x['fds'] for x in warm), 'fds_max': max(x['fds'] for x in warm)}
    assert report['rss_max_kib'] - report['rss_min_kib'] < 2048, report
    assert report['fds_max'] - report['fds_min'] <= 2, report
    print('SOAK PASS ' + json.dumps(report), flush=True)


def remote_device(remote, config, private=None):
    """The API's client configuration on `wgremote` (wg-quick fields applied by
    hand). Only the test destinations are routed into the tunnel: the endpoint
    stays on-link."""
    values = {}
    for line in config.splitlines():
        if '=' in line and not line.startswith('#'):
            key, value = (x.strip() for x in line.split('=', 1))
            values[key] = value
    sh(remote, 'ip link delete wgremote 2>/dev/null || true')
    execute(remote, 'ip', 'link', 'add', 'wgremote', 'type', 'wireguard')
    execute(remote, 'wg', 'setconf', 'wgremote', '/dev/stdin', data=(
        f'[Interface]\nPrivateKey={private or values["PrivateKey"]}\n[Peer]\nPublicKey={values["PublicKey"]}\n'
        f'Endpoint={values["Endpoint"]}\nAllowedIPs={values["AllowedIPs"]}\nPersistentKeepalive=1\n'))
    execute(remote, 'ip', 'address', 'add', values['Address'], 'dev', 'wgremote')
    execute(remote, 'ip', 'link', 'set', 'wgremote', 'up')
    for route in ('192.168.9.0/24', '192.0.2.20/32', '10.77.0.1/32'):
        execute(remote, 'ip', 'route', 'replace', route, 'dev', 'wgremote')


def server_peer(api, name):
    return next(p for p in api('GET', '/api/v1/server', expect=200)[1]['peers'] if p['name'] == name)


def remote_access(gateway, client, peer, remote, api):
    """The gateway as a WireGuard server (phsrv0): a remote device on the uplink
    side reaches the LANs in every mode and exits only as the gateway does."""
    assert api('GET', '/api/v1/capabilities', expect=200)[1]['vpn_server'] is True
    status = api('GET', '/api/v1/server', expect=200)[1]
    assert (status['enabled'], status['up'], status['peers']) == (False, False, []), status
    for body, error in [({'action': 'configure', 'port': 8443}, 'invalid_server_port'),
                        ({'action': 'configure', 'port': 9999}, 'server_ports_conflict'),
                        ({'action': 'configure', 'dns': '1.1.1'}, 'invalid_server_dns'),
                        ({'action': 'add_peer', 'name': 'x', 'extra': 1}, 'invalid_server_request'),
                        ({'action': 'add_peer', 'name': ''}, 'invalid_peer_name'),
                        ({'action': 'remove_peer', 'id': 9}, 'invalid_server_peer'),
                        ({'action': 'reboot'}, 'invalid_server_action')]:
        assert api('POST', '/api/v1/server', body) == (400, {'error': error}), (body, error)
    status = api('POST', '/api/v1/server', {'action': 'configure', 'enabled': True}, expect=200)[1]
    assert status['up'] is True and status['error'] is None, status
    assert execute(gateway, 'wg', 'show', 'phsrv0', 'listen-port').stdout.strip() == '51820'
    assert 'lookup 17720' in execute(gateway, 'ip', 'rule').stdout
    added = api('POST', '/api/v1/server', {'action': 'add_peer', 'name': 'Remote', 'exit': True}, expect=200)[1]
    config = added['config']
    for line in ('Address = 10.97.0.2/32', f'PublicKey = {status["public_key"]}', 'Endpoint = 192.0.2.10:51820', 'AllowedIPs = 0.0.0.0/0'):
        assert line in config, line
    private = next(l.split('=', 1)[1].strip() for l in config.splitlines() if l.startswith('PrivateKey'))
    server_private = json.loads(execute(gateway, 'cat', '/var/lib/phoenix/server-private.json').stdout)['private_key']
    remote_device(remote, config)
    wait_for(lambda: server_peer(api, 'Remote')['connected'], 15, 'no handshake from the remote device')
    print('Remote access: validation codes, server up on phsrv0, client configuration, handshake PASS')
    # Blocked gateway: the LANs are reachable, Internet is not; nothing from the LANs inward.
    assert vpn_state(api) == 'blocked'
    assert reachable(remote, 'http://192.168.9.20:9000'), 'remote device cannot reach the LAN'
    assert not reachable(remote, 'http://192.0.2.20:8000'), 'remote device exits while the gateway is blocked'
    assert not reachable(client, 'http://10.97.0.2:8000'), 'LAN opened a connection to the remote device'
    api('POST', '/api/v1/vpn', {'action': 'direct'}, expect=202)
    wait_for(lambda: api('GET', '/api/v1/status')[1]['direct'], 10, 'direct mode not active')
    assert reachable(remote, 'http://192.0.2.20:8000'), 'remote device exit (NAT) failed in direct mode'
    api('POST', '/api/v1/server', {'action': 'update_peer', 'id': 1, 'exit': False}, expect=200)
    assert not reachable(remote, 'http://192.0.2.20:8000'), 'exit kept after it was turned off'
    assert reachable(remote, 'http://192.168.9.20:9000'), 'LAN lost with the exit turned off'
    api('POST', '/api/v1/server', {'action': 'update_peer', 'id': 1, 'lan': False}, expect=200)
    assert not reachable(remote, 'http://192.168.9.20:9000'), 'LAN kept after it was turned off'
    api('POST', '/api/v1/server', {'action': 'update_peer', 'id': 1, 'lan': True, 'exit': True}, expect=200)
    print('Remote access: LAN in blocked mode, exit only in direct mode with NAT, per-device switches PASS')
    # VPN mode: the device exits through the gateway's tunnel, never directly.
    profile, private_gateway = wireguard_peer(gateway, peer)
    api('POST', '/api/v1/vpn', {'action': 'wireguard', 'profile': profile}, expect=202)
    wait_for(lambda: vpn_state(api) == 'connected', 30, 'gateway tunnel not connected')
    assert 'iif phsrv0 lookup 17700' in execute(gateway, 'ip', 'rule').stdout
    assert reachable(remote, 'http://10.77.0.1:8000'), 'remote device exit through the gateway tunnel failed'
    lose_tunnel(gateway, peer)
    assert not reachable(remote, 'http://192.0.2.20:8000'), 'remote device fell back to direct on tunnel loss'
    assert reachable(remote, 'http://192.168.9.20:9000'), 'LAN lost with the gateway tunnel'
    api('POST', '/api/v1/vpn', {'action': 'disconnect'}, expect=202)
    wait_for(lambda: vpn_state(api) == 'blocked', 10, 'disconnect did not block')
    status = api('GET', '/api/v1/server', expect=200)[1]
    device = status['peers'][0]
    assert device['rx_bytes'] > 0 and device['tx_bytes'] > 0 and device['endpoint'].startswith('192.0.2.21:'), device
    text = json.dumps(status)
    for secret in (private, server_private, private_gateway):
        assert secret not in text, 'private key in the server status'
    print('Remote access: exit through the VPN, no direct fallback on tunnel loss, traffic counters, no keys in the API PASS')
    # Restart: the saved server comes back with its devices.
    restart_worker(gateway)
    wait_for(lambda: api('GET', '/api/v1/server')[1].get('up') is True, 15, 'server not restored after a worker restart')
    wait_for(lambda: reachable(remote, 'http://192.168.9.20:9000'), 20, 'remote device lost after a worker restart')
    api('POST', '/api/v1/server', {'action': 'remove_peer', 'id': 1}, expect=200)
    assert execute(gateway, 'wg', 'show', 'phsrv0', 'peers').stdout.strip() == ''
    assert not reachable(remote, 'http://192.168.9.20:9000'), 'removed device still reaches the LAN'
    print('Remote access: restored after a worker restart, removed device locked out PASS')
    if (ROOT / ROSENPASS).exists():
        remote_post_quantum(gateway, remote, api, status['public_key'])
    else:
        print('Remote access post-quantum: SKIPPED (run tools/rosenpass-build.sh first)')
    status = api('POST', '/api/v1/server', {'action': 'configure', 'enabled': False}, expect=200)[1]
    assert status['up'] is False
    assert execute(gateway, 'ip', 'link', 'show', 'phsrv0', check=False).returncode != 0, 'phsrv0 left after disabling'
    rules = execute(gateway, 'ip', 'rule').stdout
    assert 'lookup 17720' not in rules and 'iif phsrv0' not in rules, rules
    assert 'phsrv0' not in execute(gateway, 'nft', 'list', 'ruleset').stdout, 'server rules left in the firewall'
    sh(remote, 'ip link delete wgremote')
    print('Remote access: disabling removes interface, routes and firewall rules PASS')


def remote_post_quantum(gateway, remote, api, server_public):
    """Per-device strict post-quantum: the device's WireGuard handshake needs
    the Rosenpass key exchanged with the gateway's responder."""
    private = execute(remote, 'wg', 'genkey').stdout.strip()
    public = execute(remote, 'wg', 'pubkey', data=private).stdout.strip()
    added = api('POST', '/api/v1/server', {'action': 'add_peer', 'name': 'Phoenix 2', 'pq': True, 'public_key': public}, expect=200)[1]
    peer_id, config = added['peer']['id'], added['config']
    assert '# PrivateKey = ' in config and 'Rosenpass verso 192.0.2.10:9999' in config, config
    assert server_peer(api, 'Phoenix 2')['pq_status']['state'] == 'waiting'
    curl = ['curl', '-sk', '--noproxy', '*', '--max-time', '20', '-H', 'Authorization: Bearer ' + api.token]
    upload = curl + ['-o', '/dev/null', '-w', '%{http_code}', '-H', 'Origin: https://127.0.0.1:8443',
                     '-H', 'Content-Type: application/octet-stream', '--data-binary']
    sh(gateway, 'head -c 1000 /dev/zero > /tmp/short.pk')
    url = f'https://127.0.0.1:8443/api/v1/server/pq-key?peer={peer_id}'
    assert execute(gateway, *upload, '@/tmp/short.pk', url).stdout == '400'
    execute(gateway, *curl, '-o', '/tmp/gateway.pk', 'https://127.0.0.1:8443/api/v1/vpn/pq/public-key')
    sh(remote, f'rm -rf /tmp/rr && mkdir /tmp/rr && /workspace/{ROSENPASS} gen-keys --secret-key /tmp/rr/sk --public-key /tmp/rr/pk')
    copy_file(f'{gateway}:/tmp/gateway.pk', f'{remote}:/tmp/rr/gateway.pk')
    copy_file(f'{remote}:/tmp/rr/pk', f'{gateway}:/tmp/remote.pk')
    assert execute(gateway, *upload, '@/tmp/remote.pk', url).stdout == '200'
    remote_device(remote, config, private)
    wait_for(lambda: len(rosenpass_pids(gateway)) == 1, 15, 'server Rosenpass responder not started')
    time.sleep(6)
    assert execute(remote, 'wg', 'show', 'wgremote', 'latest-handshakes').stdout.split()[1] == '0', 'handshake without a Rosenpass key'
    assert not reachable(remote, 'http://192.168.9.20:9000'), 'post-quantum device reached the LAN without a Rosenpass key'
    print('Remote access post-quantum: key upload, responder up, no handshake before the exchange PASS')
    execute(remote, 'sh', '-c', 'cat > /tmp/rr/client.toml', data=(
        'public_key = "/tmp/rr/pk"\nsecret_key = "/tmp/rr/sk"\nlisten = []\nverbosity = "Quiet"\n\n'
        f'[[peers]]\npublic_key = "/tmp/rr/gateway.pk"\nendpoint = "192.0.2.10:9999"\ndevice = "wgremote"\npeer = "{server_public}"\n'))
    docker('exec', '-d', remote, 'sh', '-c', f'exec /workspace/{ROSENPASS} exchange-config /tmp/rr/client.toml >/tmp/rr/log 2>&1')
    wait_for(lambda: server_peer(api, 'Phoenix 2')['pq_status']['state'] == 'exchanged', 40, 'no Rosenpass exchange with the server')
    wait_for(lambda: reachable(remote, 'http://192.168.9.20:9000'), 20, 'post-quantum device cannot reach the LAN')
    server_psk = dict(l.split('\t') for l in execute(gateway, 'wg', 'show', 'phsrv0', 'preshared-keys').stdout.split('\n') if l)[public]
    remote_psk = execute(remote, 'wg', 'show', 'wgremote', 'preshared-keys').stdout.split()[1]
    assert server_psk == remote_psk and server_psk != '(none)', 'server and device hold different preshared keys'
    assert server_psk not in json.dumps(api('GET', '/api/v1/server')[1]), 'preshared key in the server status'
    print('Remote access post-quantum: Rosenpass exchange, same PSK on both ends, LAN traffic PASS')
    # Responder loss: the exchanged key stays until its lifetime ends, the
    # responder restarts and the device re-exchanges at its next rekey.
    pids = rosenpass_pids(gateway)
    sh(gateway, 'kill ' + pids[0])
    wait_for(lambda: api('GET', '/api/v1/server')[1]['error'] == 'pq_daemon_stopped', 10, 'responder loss not reported')
    assert reachable(remote, 'http://192.168.9.20:9000'), 'outage while the exchanged key was still valid'
    wait_for(lambda: api('GET', '/api/v1/server')[1]['error'] is None and rosenpass_pids(gateway) not in ([], pids), 20, 'responder not restarted')
    started = time.monotonic()
    wait_for(lambda: server_peer(api, 'Phoenix 2')['pq_status']['exchanges'] >= 1, 150, 'no exchange with the restarted responder')
    assert server_peer(api, 'Phoenix 2')['pq_status']['state'] == 'exchanged'
    assert reachable(remote, 'http://192.168.9.20:9000'), 'LAN lost after the new exchange'
    print(f'Remote access post-quantum: responder loss reported, restarted, new exchange after {time.monotonic() - started:.0f} s, no outage PASS')
    api('POST', '/api/v1/server', {'action': 'remove_peer', 'id': peer_id}, expect=200)
    wait_for(lambda: rosenpass_pids(gateway) == [], 10, 'responder left running without post-quantum devices')
    assert not any(n.startswith('server-peer') for n in execute(gateway, 'ls', '/var/lib/phoenix/pq').stdout.split()), 'device key left'
    for pid in rosenpass_pids(remote):
        sh(remote, 'kill ' + pid)
    print('Remote access post-quantum: removal stops the responder and drops the device key PASS')

def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--soak', type=int, default=0, metavar='SECONDS', help='30..1200 seconds of API cycles')
    parser.add_argument('--keep', action='store_true', help='keep containers and networks for debugging')
    options = parser.parse_args()
    if options.soak and not 30 <= options.soak <= 1200:
        parser.error('--soak must be 30..1200 seconds')
    if not BINARY.exists():
        raise SystemExit('Build first: tools/rust-linux.sh build --release')
    if docker('image', 'inspect', IMAGE, check=False).returncode:
        docker('build', '-q', '-t', IMAGE, str(ROOT / 'platforms/linux/tests/integration'), timeout=900)
    try:
        for suffix, subnet in [('lan', '192.168.9.0/24'), ('wan', '192.0.2.0/24')]:
            name = prefix + '-' + suffix
            docker('network', 'create', '--opt', 'com.docker.network.bridge.enable_ip_masquerade=false', '--subnet', subnet, name)
            networks.append(name)
        gateway, client, peer, peer2 = [prefix + '-' + n for n in ('gateway', 'client', 'peer', 'peer2')]
        for name, network, ip, extra in [
                (gateway, networks[1], '192.0.2.10', ['--cap-add', 'SYS_ADMIN', '--security-opt', 'apparmor=unconfined',
                                                      '--mount', f'type=bind,source={BINARY},target=/mnt/phoenix,readonly']),
                (client, networks[0], '192.168.9.20', []),
                (peer, networks[1], '192.0.2.20', []),
                (peer2, networks[1], '192.0.2.21', [])]:
            docker('run', '-d', '--init', '--name', name, '--cap-add', 'NET_ADMIN',
                   '--sysctl', 'net.ipv4.conf.all.rp_filter=0', '--sysctl', 'net.ipv4.conf.default.rp_filter=0',
                   '--network', network, '--ip', ip, *extra,
                   '--mount', f'type=bind,source={ROOT},target=/workspace,readonly', IMAGE, 'sleep', '1800')
            containers.append(name)
        docker('network', 'connect', '--ip', '192.168.9.10', networks[0], gateway)
        execute(client, 'ip', 'route', 'replace', 'default', 'via', '192.168.9.10')
        execute(gateway, 'ip', 'link', 'add', 'usbtest', 'type', 'dummy')
        docker('exec', '-d', peer, 'python3', '-m', 'http.server', '8000', '--bind', '0.0.0.0')
        docker('exec', '-d', peer2, 'python3', '-m', 'http.server', '8000', '--bind', '0.0.0.0')
        docker('exec', '-d', client, 'python3', '-m', 'http.server', '9000', '--bind', '0.0.0.0')
        links = json.loads(execute(gateway, 'ip', '-j', 'address', 'show').stdout)
        def by_ip(address):
            return next(l['ifname'] for l in links if any(a.get('local') == address for a in l.get('addr_info', [])))
        names = {'ap': by_ip('192.168.9.10'), 'uplink': by_ip('192.0.2.10'), 'usb': 'usbtest', 'vpn': 'phwg0'}
        prepare_gateway(gateway, names)
        api = start(gateway, 'rust')
        try:
            scenario(gateway, client, peer, api, names, full=True, peer2=peer2)
            time.sleep(2)
            report = {'worker_kib': rss(gateway, 'worker'), 'frontend_kib': rss(gateway, 'frontend')}
            if options.soak:
                soak(gateway, client, peer, api, options.soak)
        except BaseException:
            print('--- worker log ---\n' + execute(gateway, 'cat', '/tmp/worker.log', check=False).stdout[-4000:])
            print('--- frontend log ---\n' + execute(gateway, 'cat', '/tmp/frontend.log', check=False).stdout[-4000:])
            raise
        stop(gateway)
        assert execute(gateway, 'cat', '/proc/sys/net/ipv4/ip_forward').stdout.strip() == '0', 'forwarding left on after stop'
        execute(gateway, '/opt/phoenix-releases/test/bin/phoenix', 'stop-guard')
        assert 'phoenix_stop' in execute(gateway, 'nft', 'list', 'tables').stdout
        execute(gateway, 'nft', 'delete', 'table', 'inet', 'phoenix_stop')
        sh(gateway, 'echo 0 > /proc/sys/net/ipv4/ip_forward')
        print('Shutdown: forwarding off, stop guard table installed PASS')
        print('RSS (KiB, after scenario): ' + json.dumps(report))
        print('RUST BLACKBOX PASS')
    finally:
        if options.keep:
            print('Kept for debugging: ' + ' '.join(containers + networks))
        else:
            for name in reversed(containers):
                docker('rm', '-f', name, check=False)
            for name in reversed(networks):
                docker('network', 'rm', name, check=False)


if __name__ == '__main__':
    main()
