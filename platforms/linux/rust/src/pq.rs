//! Post-quantum preshared keys for WireGuard through Rosenpass (Linux only).
//!
//! Strict mode only. A profile with `pq` never carries a static
//! PresharedKey: its peer starts with a random one, so no WireGuard handshake
//! can succeed until the upstream `rosenpass` daemon has exchanged a key with
//! the server and Phoenix has copied it into the peer. Every later key (about
//! every two minutes) replaces it; when Rosenpass declares a key stale it
//! writes a random one, and Phoenix applies that too (fail closed). A
//! successful handshake therefore always used a Rosenpass key.
//!
//! The daemon runs as a transient systemd unit (`phoenix-pq.service`) with a
//! dynamic UID, no capabilities and IPv4 only towards the Rosenpass endpoint.
//! It sees only `run_dir`, bind-mounted at /run/phoenix-pq: a root-owned
//! directory (0711, not listable) with copies of its keys and configuration
//! (secret 0604) and the pre-created key output file (0602), the only thing
//! it can write. On the host the parent of `run_dir` is 0700, so no other
//! user reaches those files. (systemd credentials would be tidier but fail in
//! containers.) The daemon's stdout ("output-key ... exchanged|stale") comes
//! back through `systemd-run --pipe`. The worker keeps CAP_SETUID/CAP_SETGID
//! out of its own bounding set.
//! `launcher: "direct"` (target.json) runs the daemon as a child of the worker
//! instead: only for test containers without systemd.
use crate::error::{invalid, unavailable, Error, Result};
use crate::fsutil;
use crate::json::{self, json, Value};
use crate::py::{self, Clock};
use crate::runner::Runner;
use crate::wireguard;
use base64::Engine;
use std::fs::{self, OpenOptions};
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{Ipv4Addr, SocketAddrV4};
use std::os::unix::fs::{OpenOptionsExt, PermissionsExt};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::{Arc, Mutex};

/// Classic McEliece 460896 public key, Rosenpass's static key (raw file).
pub const PUBLIC_KEY_LEN: usize = 524_160;
/// Classic McEliece 460896 secret key as Rosenpass stores it (raw file).
pub const SECRET_KEY_LEN: usize = 13_568;
/// Rosenpass erases a key that was not renewed within this many seconds;
/// Phoenix replaces an older key itself if the daemon stays silent.
pub const KEY_LIFETIME: f64 = 180.0;
const GUARD_MARGIN: f64 = 10.0;
pub const UNIT: &str = "phoenix-pq.service";
/// Where `run_dir` appears inside the transient unit.
const BOUND: &str = "/run/phoenix-pq";
const MAX_LINE: u64 = 512;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Launcher {
    Systemd,
    Direct,
}

/// A transient unit: its name and where its run directory appears inside.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Unit {
    pub name: &'static str,
    bound: &'static str,
}

/// The gateway as Rosenpass initiator for its own WireGuard client profile.
pub const CLIENT: Unit = Unit { name: UNIT, bound: BOUND };
/// The gateway as Rosenpass responder for the peers of its WireGuard server.
pub const SERVER: Unit = Unit { name: "phoenix-pq-server.service", bound: "/run/phoenix-pq-server" };

/// One Rosenpass peer of a session. `name` selects its files: empty for the
/// client's single peer (`peer.pk`, `osk`), digits otherwise (`peer-N.pk`,
/// `osk-N`).
#[derive(Debug, Clone)]
pub struct PeerSpec {
    pub name: String,
    pub key: Vec<u8>,
    /// None: the peer initiates (server side).
    pub endpoint: Option<SocketAddrV4>,
}

fn peer_file(name: &str) -> String {
    if name.is_empty() { "peer.pk".into() } else { format!("peer-{name}.pk") }
}

fn osk_file(name: &str) -> String {
    if name.is_empty() { "osk".into() } else { format!("osk-{name}") }
}

/// target.json `rosenpass` plus the state directory.
#[derive(Debug, Clone)]
pub struct Settings {
    pub binary: PathBuf,
    pub launcher: Launcher,
    /// Keys: `self.sk` (0600), `self.pk`, `peer.pk` (0644); directory 0700.
    pub keys: PathBuf,
    /// Per session: config.toml, key copies and the `osk` output. Its parent
    /// directory is kept 0700.
    pub run_dir: PathBuf,
}

const DEFAULT_BINARY: &str = "/opt/phoenix/bin/rosenpass";
const DEFAULT_RUN_DIR: &str = "/run/phoenix/rosenpass/unit";

impl Settings {
    /// None when the target has no Rosenpass binary or no usable launcher
    /// (capability `pq_rosenpass` off). `config` is target.json's
    /// `rosenpass` object, if any.
    pub fn from_config(config: Option<&Value>, state_dir: &Path) -> Result<Option<Settings>> {
        let object = match config {
            None | Some(Value::Null) => None,
            Some(value) => Some(json::object(value).map_err(|_| Error::Invalid("invalid_rosenpass_config".into()))?),
        };
        let text = |key: &str, default: &str| -> Result<String> {
            match object.and_then(|o| o.get(key)) {
                None => Ok(default.to_string()),
                Some(Value::String(s)) if s.starts_with('/') && !s.contains('"') && !s.contains('\n') && !s.contains(':') && Path::new(s).parent().is_some_and(|p| p != Path::new("/")) => Ok(s.clone()),
                Some(_) => invalid("invalid_rosenpass_config"),
            }
        };
        let binary = PathBuf::from(text("binary", DEFAULT_BINARY)?);
        let run_dir = PathBuf::from(text("run_dir", DEFAULT_RUN_DIR)?);
        let launcher = match object.and_then(|o| o.get("launcher")).map(Value::as_str) {
            None | Some(Some("systemd")) => Launcher::Systemd,
            Some(Some("direct")) => Launcher::Direct,
            _ => return invalid("invalid_rosenpass_config"),
        };
        if !binary.is_file() || (launcher == Launcher::Systemd && !Path::new("/run/systemd/system").is_dir()) {
            return Ok(None);
        }
        Ok(Some(Settings { binary, launcher, keys: state_dir.join("pq"), run_dir }))
    }

    fn secret(&self) -> PathBuf {
        self.keys.join("self.sk")
    }
    fn public(&self) -> PathBuf {
        self.keys.join("self.pk")
    }
    fn peer(&self) -> PathBuf {
        self.keys.join("peer.pk")
    }
    /// Run directory of the server-side unit, next to the client's.
    pub fn server_dir(&self) -> PathBuf {
        self.run_dir.with_file_name("server")
    }
}

/// Short, non-secret identifier of a public key for the panel.
pub fn fingerprint(data: &[u8]) -> String {
    crate::package::sha256_hex(data)[..16].to_string()
}

/// Serializes key generation and peer key replacement.
static KEYS: Mutex<()> = Mutex::new(());

fn read_exact_len(path: &Path, len: usize) -> Result<Vec<u8>> {
    let file = OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(path)?;
    let mut data = Vec::with_capacity(len);
    file.take(len as u64 + 1).read_to_end(&mut data)?;
    if data.len() != len {
        return invalid("invalid_pq_key_file");
    }
    Ok(data)
}

fn write_file(path: &Path, data: &[u8], mode: u32) -> Result<()> {
    let parent = path.parent().unwrap_or_else(|| Path::new("."));
    let temporary = parent.join(format!(".pq-{}", py::token_hex(6)));
    let result = (|| -> Result<()> {
        let mut file = OpenOptions::new().write(true).create_new(true).mode(0o600).custom_flags(libc::O_NOFOLLOW).open(&temporary)?;
        file.write_all(data)?;
        file.sync_all()?;
        fs::set_permissions(&temporary, fs::Permissions::from_mode(mode))?;
        fs::rename(&temporary, path)?;
        fsutil::fsync_dir(parent)
    })();
    if result.is_err() {
        let _ = fs::remove_file(&temporary);
    }
    result
}

/// Gateway keypair, generated on first use with `rosenpass gen-keys`.
/// Returns the public key.
pub fn gateway_public_key(settings: &Settings, run: &dyn Runner) -> Result<Vec<u8>> {
    let _guard = KEYS.lock().unwrap_or_else(|e| e.into_inner());
    fsutil::ensure_dir(&settings.keys, 0o700, 0o077, "pq_key_directory_permissions")?;
    if fsutil::exists(&settings.secret()) && fsutil::exists(&settings.public()) {
        let secret = fsutil::read_private(&settings.secret(), "pq_secret_key_permissions")?;
        if secret.len() != SECRET_KEY_LEN {
            return invalid("invalid_pq_key_file");
        }
        return read_exact_len(&settings.public(), PUBLIC_KEY_LEN);
    }
    let token = py::token_hex(6);
    let (secret, public) = (settings.keys.join(format!(".new-{token}.sk")), settings.keys.join(format!(".new-{token}.pk")));
    let generated = (|| -> Result<Vec<u8>> {
        let binary = settings.binary.to_string_lossy();
        run.run(&[&binary, "gen-keys", "--secret-key", &secret.to_string_lossy(), "--public-key", &public.to_string_lossy()])?;
        // gen-keys follows the umask; the directory is 0700 meanwhile.
        fs::set_permissions(&secret, fs::Permissions::from_mode(0o600))?;
        if fsutil::read_private_limited(&secret, SECRET_KEY_LEN as u64 + 1, "pq_secret_key_permissions")?.len() != SECRET_KEY_LEN {
            return invalid("invalid_pq_key_file");
        }
        let data = read_exact_len(&public, PUBLIC_KEY_LEN)?;
        fs::set_permissions(&public, fs::Permissions::from_mode(0o644))?;
        fs::rename(&secret, settings.secret())?;
        fs::rename(&public, settings.public())?;
        fsutil::fsync_dir(&settings.keys)?;
        Ok(data)
    })();
    if generated.is_err() {
        let _ = fs::remove_file(&secret);
        let _ = fs::remove_file(&public);
    }
    generated
}

/// Replace the server's Rosenpass public key (takes effect at the next connect).
pub fn store_peer_key(settings: &Settings, data: &[u8]) -> Result<String> {
    if data.len() != PUBLIC_KEY_LEN {
        return invalid("invalid_pq_public_key");
    }
    let _guard = KEYS.lock().unwrap_or_else(|e| e.into_inner());
    fsutil::ensure_dir(&settings.keys, 0o700, 0o077, "pq_key_directory_permissions")?;
    write_file(&settings.peer(), data, 0o644)?;
    Ok(fingerprint(data))
}

/// `forget`: drop the server pairing. The gateway key pair stays: it is the
/// device's identity, already installed on servers.
pub fn forget_peer_key(settings: &Settings) -> Result<()> {
    let _guard = KEYS.lock().unwrap_or_else(|e| e.into_inner());
    match fs::remove_file(settings.peer()) {
        Err(error) if error.kind() != std::io::ErrorKind::NotFound => Err(error.into()),
        _ => Ok(()),
    }
}

fn server_peer_path(settings: &Settings, id: u8) -> PathBuf {
    settings.keys.join(format!("server-peer-{id}.pk"))
}

/// Rosenpass public key of peer `id` of the gateway's WireGuard server.
pub fn store_server_peer_key(settings: &Settings, id: u8, data: &[u8]) -> Result<String> {
    if data.len() != PUBLIC_KEY_LEN {
        return invalid("invalid_pq_public_key");
    }
    let _guard = KEYS.lock().unwrap_or_else(|e| e.into_inner());
    fsutil::ensure_dir(&settings.keys, 0o700, 0o077, "pq_key_directory_permissions")?;
    write_file(&server_peer_path(settings, id), data, 0o644)?;
    Ok(fingerprint(data))
}

pub fn server_peer_key(settings: &Settings, id: u8) -> Option<Vec<u8>> {
    read_exact_len(&server_peer_path(settings, id), PUBLIC_KEY_LEN).ok()
}

pub fn remove_server_peer_key(settings: &Settings, id: u8) -> Result<()> {
    let _guard = KEYS.lock().unwrap_or_else(|e| e.into_inner());
    match fs::remove_file(server_peer_path(settings, id)) {
        Err(error) if error.kind() != std::io::ErrorKind::NotFound => Err(error.into()),
        _ => Ok(()),
    }
}

pub fn peer_key_fingerprint(settings: &Settings) -> Option<String> {
    read_exact_len(&settings.peer(), PUBLIC_KEY_LEN).ok().map(|data| fingerprint(&data))
}

pub fn gateway_key_fingerprint(settings: &Settings) -> Option<String> {
    read_exact_len(&settings.public(), PUBLIC_KEY_LEN).ok().map(|data| fingerprint(&data))
}

/// Validated `pq` part of a WireGuard command: `{"endpoint": "host:port"}`.
/// The host is an IPv4 address or a name resolved like WireGuard endpoints
/// (DoH over the selected uplink), never by the system resolver.
pub fn parse_config(value: &Value) -> Result<Value> {
    let object = json::object(value).map_err(|_| Error::Invalid("invalid_pq_config".into()))?;
    if object.keys().any(|k| k != "endpoint") {
        return invalid("invalid_pq_config");
    }
    let endpoint = object.get("endpoint").and_then(Value::as_str).ok_or_else(|| Error::Invalid("invalid_pq_endpoint".into()))?;
    let (host, port) = endpoint_parts(endpoint)?;
    Ok(json!({"endpoint": format!("{host}:{port}")}))
}

/// ("a.b.c.d" or lowercase host name, port 1..=65535).
pub fn endpoint_parts(text: &str) -> Result<(String, u16)> {
    let bad = || Error::Invalid("invalid_pq_endpoint".into());
    let (host, port) = text.rsplit_once(':').ok_or_else(bad)?;
    if !py::is_digits(port) || port.len() > 5 {
        return Err(bad());
    }
    let port: u16 = port.parse().ok().filter(|p| *p > 0).ok_or_else(bad)?;
    let host = match crate::ipv4::address(host) {
        Ok(address) => address.to_string(),
        Err(_) => wireguard::hostname(host).map_err(|_| bad())?,
    };
    Ok((host, port))
}

/// Checks a profile for strict PQ use: one peer, no static PresharedKey, and
/// the server's Rosenpass public key already uploaded.
pub fn check_profile(settings: Option<&Settings>, profile: &wireguard::Profile) -> Result<()> {
    let Some(settings) = settings else {
        return unavailable("pq_unavailable");
    };
    if profile.peers.len() != 1 {
        return invalid("pq_single_peer_required");
    }
    if profile.peers.iter().any(|p| !p.preshared_key.is_empty()) {
        return invalid("pq_static_psk_unsupported");
    }
    if peer_key_fingerprint(settings).is_none() {
        return invalid("pq_peer_key_missing");
    }
    Ok(())
}

/// A random WireGuard preshared key no server can know.
pub fn random_key() -> String {
    base64::engine::general_purpose::STANDARD.encode(py::random_bytes(32))
}

/// Rosenpass configuration (TOML, v0.2.x). `dir` is how the daemon sees
/// `run_dir`.
pub fn config_text(dir: &str, listen: Ipv4Addr, endpoint: SocketAddrV4) -> String {
    config_peers(dir, &format!("{listen}:0"), &[PeerSpec { name: String::new(), key: Vec::new(), endpoint: Some(endpoint) }])
}

/// Configuration for any number of peers; `listen` is "address:port".
pub fn config_peers(dir: &str, listen: &str, peers: &[PeerSpec]) -> String {
    let mut text = format!("public_key = \"{dir}/self.pk\"\nsecret_key = \"{dir}/self.sk\"\nlisten = [\"{listen}\"]\nverbosity = \"Quiet\"\n");
    for peer in peers {
        text.push_str(&format!("\n[[peers]]\npublic_key = \"{dir}/{}\"\n", peer_file(&peer.name)));
        if let Some(endpoint) = peer.endpoint {
            text.push_str(&format!("endpoint = \"{endpoint}\"\n"));
        }
        text.push_str(&format!("key_out = \"{dir}/{}\"\n", osk_file(&peer.name)));
    }
    text
}

/// The command that starts the daemon.
pub fn launch_argv(settings: &Settings, endpoint: SocketAddrV4) -> Vec<String> {
    launch_unit(settings, CLIENT, &settings.run_dir, Some(*endpoint.ip()))
}

/// `allow`: the only address the daemon may exchange packets with; None
/// (server side) lets any address reach the responder.
pub fn launch_unit(settings: &Settings, unit: Unit, dir: &Path, allow: Option<Ipv4Addr>) -> Vec<String> {
    let binary = settings.binary.to_string_lossy().into_owned();
    match settings.launcher {
        Launcher::Direct => vec![binary, "exchange-config".into(), dir.join("config.toml").to_string_lossy().into_owned()],
        Launcher::Systemd => {
            let mut argv: Vec<String> = ["systemd-run", "--quiet", "--pipe", "--collect", "--unit", unit.name, "--service-type=exec"].iter().map(|s| s.to_string()).collect();
            let bound = unit.bound;
            let mut properties = vec![
                "DynamicUser=yes".to_string(),
                format!("RuntimeDirectory={}", bound.trim_start_matches("/run/")),
                format!("BindPaths={}:{bound}", dir.display()),
                "CapabilityBoundingSet=".into(),
                "AmbientCapabilities=".into(),
                "NoNewPrivileges=yes".into(),
                "ProtectSystem=strict".into(),
                "ProtectHome=yes".into(),
                "PrivateDevices=yes".into(),
                "PrivateTmp=yes".into(),
                "ProtectKernelTunables=yes".into(),
                "ProtectKernelModules=yes".into(),
                "ProtectKernelLogs=yes".into(),
                "ProtectControlGroups=yes".into(),
                "ProtectClock=yes".into(),
                "ProtectHostname=yes".into(),
                "ProtectProc=invisible".into(),
                "ProcSubset=pid".into(),
                "RestrictAddressFamilies=AF_INET".into(),
                "RestrictNamespaces=yes".into(),
                "RestrictRealtime=yes".into(),
                "RestrictSUIDSGID=yes".into(),
                "LockPersonality=yes".into(),
                "MemoryDenyWriteExecute=yes".into(),
                "SystemCallArchitectures=native".into(),
                "SystemCallFilter=@system-service".into(),
                "UMask=0077".into(),
                "MemoryMax=64M".into(),
                "TasksMax=8".into(),
            ];
            if let Some(address) = allow {
                properties.push(format!("IPAddressAllow={address}"));
                properties.push("IPAddressDeny=any".into());
            }
            for property in properties {
                argv.push("-p".into());
                argv.push(property);
            }
            argv.extend(["--".into(), binary, "exchange-config".into(), format!("{bound}/config.toml")]);
            argv
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum KeyEvent {
    Exchanged,
    Stale,
}

impl KeyEvent {
    pub fn as_str(&self) -> &'static str {
        match self {
            KeyEvent::Exchanged => "exchanged",
            KeyEvent::Stale => "stale",
        }
    }
}

/// `output-key peer <id> key-file "<osk>" exchanged|stale` for our output file.
pub fn parse_event(line: &str, osk: &str) -> Option<KeyEvent> {
    let (file, kind) = parse_output(line)?;
    (file == osk).then_some(kind)
}

/// Output file and kind of a key event line.
fn parse_output(line: &str) -> Option<(&str, KeyEvent)> {
    let fields: Vec<&str> = line.split_whitespace().collect();
    match fields.as_slice() {
        ["output-key", "peer", _, "key-file", file, why] if file.len() > 2 && file.starts_with('"') && file.ends_with('"') => {
            let kind = match *why {
                "exchanged" => KeyEvent::Exchanged,
                "stale" => KeyEvent::Stale,
                _ => return None,
            };
            Some((&file[1..file.len() - 1], kind))
        }
        _ => None,
    }
}

/// Peer name of an event line for a session whose files are under `inside`.
fn parse_peer_event(line: &str, inside: &str, names: &[String]) -> Option<(String, KeyEvent)> {
    let (file, kind) = parse_output(line)?;
    names.iter().find(|name| file == format!("{inside}/{}", osk_file(name))).map(|name| (name.clone(), kind))
}

#[derive(Default, Clone, Copy)]
struct PeerEvents {
    /// Number of key events seen; the latest is `last`.
    count: u64,
    last: Option<KeyEvent>,
    exchanged: u64,
}

#[derive(Default)]
struct Events {
    peers: std::collections::HashMap<String, PeerEvents>,
    ended: bool,
}

/// One running daemon. The controller applies its keys from `tick`.
pub struct Session {
    child: Child,
    launcher: Launcher,
    unit: Unit,
    events: Arc<Mutex<Events>>,
    dir: PathBuf,
    names: Vec<String>,
    /// Events already applied to WireGuard.
    pub applied: u64,
    /// Kind and wall time of the key now in the peer (None: the random
    /// initial key).
    pub current: Option<(KeyEvent, f64)>,
    pub started: f64,
}

impl Session {
    /// Writes the session files and starts the daemon. `listen`: the
    /// selected uplink's address (source of every Rosenpass datagram).
    pub fn start(settings: &Settings, run: &dyn Runner, listen: Ipv4Addr, endpoint: SocketAddrV4, clock: &Clock) -> Result<Session> {
        let peer = read_exact_len(&settings.peer(), PUBLIC_KEY_LEN).map_err(|_| Error::Invalid("pq_peer_key_missing".into()))?;
        let peers = vec![PeerSpec { name: String::new(), key: peer, endpoint: Some(endpoint) }];
        Session::start_unit(settings, run, CLIENT, &settings.run_dir, &format!("{listen}:0"), Some(*endpoint.ip()), peers, clock)
    }

    /// Any unit and peer set. `listen`: "address:port" the daemon binds.
    #[allow(clippy::too_many_arguments)]
    pub fn start_unit(settings: &Settings, run: &dyn Runner, unit: Unit, dir: &Path, listen: &str, allow: Option<Ipv4Addr>, peers: Vec<PeerSpec>, clock: &Clock) -> Result<Session> {
        let public = gateway_public_key(settings, run)?;
        let secret = fsutil::read_private(&settings.secret(), "pq_secret_key_permissions")?;
        if peers.iter().any(|p| p.key.len() != PUBLIC_KEY_LEN || !(p.name.is_empty() || p.name.bytes().all(|b| b.is_ascii_digit()))) {
            return invalid("invalid_pq_public_key");
        }
        if settings.launcher == Launcher::Systemd {
            // A unit left by a crashed worker would block the fixed name.
            run.optional(&["systemctl", "stop", unit.name])?;
            run.optional(&["systemctl", "reset-failed", unit.name])?;
        }
        let parent = dir.parent().ok_or_else(|| Error::Invalid("invalid_rosenpass_config".into()))?;
        // Only root reaches the session files on the host...
        fsutil::ensure_dir(parent, 0o700, 0o077, "pq_run_directory_permissions")?;
        if !dir.is_dir() {
            fs::DirBuilder::new().mode_compat(0o711).create(dir)?;
        }
        // ...and the daemon's dynamic UID may traverse (not list) the bound copy.
        fs::set_permissions(dir, fs::Permissions::from_mode(0o711))?;
        let systemd = settings.launcher == Launcher::Systemd;
        let inside = if systemd { unit.bound.to_string() } else { dir.to_string_lossy().into_owned() };
        write_file(&dir.join("self.sk"), &secret, if systemd { 0o604 } else { 0o600 })?;
        write_file(&dir.join("self.pk"), &public, 0o644)?;
        for peer in &peers {
            write_file(&dir.join(peer_file(&peer.name)), &peer.key, 0o644)?;
            // The daemon may only write the key output, in place (O_TRUNC).
            let osk = dir.join(osk_file(&peer.name));
            let _ = fs::remove_file(&osk);
            OpenOptions::new().write(true).create_new(true).mode(0o600).custom_flags(libc::O_NOFOLLOW).open(&osk)?;
            fs::set_permissions(&osk, fs::Permissions::from_mode(if systemd { 0o602 } else { 0o600 }))?;
        }
        write_file(&dir.join("config.toml"), config_peers(&inside, listen, &peers).as_bytes(), 0o644)?;
        let names: Vec<String> = peers.into_iter().map(|p| p.name).collect();
        let argv = launch_unit(settings, unit, dir, allow);
        let mut child = Command::new(&argv[0])
            .args(&argv[1..])
            .env("LC_ALL", "C")
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::null())
            .spawn()
            .map_err(|_| Error::Network("pq_daemon_start_failed".into()))?;
        let stdout = child.stdout.take().expect("piped stdout");
        let events = Arc::new(Mutex::new(Events::default()));
        let shared = Arc::clone(&events);
        let known = names.clone();
        std::thread::spawn(move || {
            let mut reader = BufReader::new(stdout);
            loop {
                let mut line = Vec::new();
                match (&mut reader).take(MAX_LINE).read_until(b'\n', &mut line) {
                    Ok(0) | Err(_) => break,
                    Ok(_) => {}
                }
                if line.last() != Some(&b'\n') && line.len() as u64 >= MAX_LINE {
                    // Overlong line: skip the rest of it.
                    let mut sink = Vec::new();
                    if reader.read_until(b'\n', &mut sink).unwrap_or(0) == 0 {
                        break;
                    }
                    continue;
                }
                if let Some((name, event)) = parse_peer_event(&String::from_utf8_lossy(&line), &inside, &known) {
                    let mut events = shared.lock().unwrap_or_else(|e| e.into_inner());
                    let peer = events.peers.entry(name).or_default();
                    peer.count += 1;
                    peer.last = Some(event);
                    if event == KeyEvent::Exchanged {
                        peer.exchanged += 1;
                    }
                }
            }
            shared.lock().unwrap_or_else(|e| e.into_inner()).ended = true;
        });
        Ok(Session { child, launcher: settings.launcher, unit, events, dir: dir.to_path_buf(), names, applied: 0, current: None, started: clock() })
    }

    /// The newest event not yet applied: (count, kind).
    pub fn pending(&self) -> Option<(u64, KeyEvent)> {
        self.pending_since("", self.applied)
    }

    /// The newest event of peer `name` after event number `applied`.
    pub fn pending_since(&self, name: &str, applied: u64) -> Option<(u64, KeyEvent)> {
        let events = self.events.lock().unwrap_or_else(|e| e.into_inner());
        let peer = events.peers.get(name).copied().unwrap_or_default();
        match peer.last {
            Some(kind) if peer.count > applied => Some((peer.count, kind)),
            _ => None,
        }
    }

    pub fn exchanges(&self) -> u64 {
        self.exchanges_of("")
    }

    pub fn exchanges_of(&self, name: &str) -> u64 {
        self.events.lock().unwrap_or_else(|e| e.into_inner()).peers.get(name).map(|p| p.exchanged).unwrap_or(0)
    }

    /// False once the daemon (or its systemd-run client) exited.
    pub fn alive(&mut self) -> bool {
        let ended = self.events.lock().unwrap_or_else(|e| e.into_inner()).ended;
        !ended && matches!(self.child.try_wait(), Ok(None))
    }

    /// The key Rosenpass wrote last (base64, 32 bytes).
    pub fn read_key(&self) -> Result<String> {
        self.read_key_of("")
    }

    pub fn read_key_of(&self, name: &str) -> Result<String> {
        if !self.names.iter().any(|n| n == name) {
            return invalid("invalid_pq_output");
        }
        let file = OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(self.dir.join(osk_file(name)))?;
        let mut data = Vec::new();
        file.take(64).read_to_end(&mut data)?;
        let text = String::from_utf8(data).map_err(|_| Error::Invalid("invalid_pq_output".into()))?;
        wireguard::key(py::strip(&text)).map_err(|_| Error::Invalid("invalid_pq_output".into()))
    }

    pub fn stop(mut self, run: &dyn Runner) {
        if self.launcher == Launcher::Systemd {
            let _ = run.optional(&["systemctl", "stop", self.unit.name]);
        }
        let _ = self.child.kill();
        let _ = self.child.wait();
        for name in &self.names {
            let _ = fs::remove_file(self.dir.join(osk_file(name)));
        }
        for name in ["self.sk", "config.toml"] {
            let _ = fs::remove_file(self.dir.join(name));
        }
    }

    /// Non-secret status for the API.
    pub fn status(&self, now: f64) -> Value {
        let (state, age) = match self.current {
            None => ("waiting", None),
            Some((kind, at)) => (kind.as_str(), Some((now - at).max(0.0).round() as i64)),
        };
        json!({"state": state, "key_age_s": age, "exchanges": self.exchanges()})
    }
}

/// `DirBuilder::mode` under a name that reads as intent at the call site.
trait ModeCompat {
    fn mode_compat(&mut self, mode: u32) -> &mut Self;
}

impl ModeCompat for fs::DirBuilder {
    fn mode_compat(&mut self, mode: u32) -> &mut Self {
        use std::os::unix::fs::DirBuilderExt;
        self.mode(mode)
    }
}

/// True when a key applied at `at` has outlived Rosenpass's lifetime.
pub fn expired(at: f64, now: f64) -> bool {
    now - at > KEY_LIFETIME + GUARD_MARGIN
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::fsutil::testdir::TempDir;

    fn settings(dir: &Path, launcher: Launcher) -> Settings {
        Settings { binary: PathBuf::from("/opt/phoenix/bin/rosenpass"), launcher, keys: dir.join("pq"), run_dir: dir.join("run") }
    }

    #[test]
    fn endpoints() {
        assert_eq!(endpoint_parts("192.0.2.1:9999").unwrap(), ("192.0.2.1".into(), 9999));
        assert_eq!(endpoint_parts("VPN.Example.org:1").unwrap(), ("vpn.example.org".into(), 1));
        for bad in ["192.0.2.1", "192.0.2.1:0", "192.0.2.1:65536", "host:+1", ":9999", "a b:1", "[::1]:9999", "999.1.1.1:5"] {
            assert_eq!(endpoint_parts(bad).unwrap_err().code(), "invalid_pq_endpoint", "{bad}");
        }
        assert_eq!(parse_config(&json!({"endpoint": "192.0.2.1:9999"})).unwrap(), json!({"endpoint": "192.0.2.1:9999"}));
        assert_eq!(parse_config(&json!({"endpoint": "a:1", "x": 1})).unwrap_err().code(), "invalid_pq_config");
        assert_eq!(parse_config(&json!("a:1")).unwrap_err().code(), "invalid_pq_config");
    }

    #[test]
    fn config_and_events() {
        let endpoint = SocketAddrV4::new(Ipv4Addr::new(192, 0, 2, 20), 9999);
        let text = config_text("/run/phoenix-pq", Ipv4Addr::new(192, 0, 2, 2), endpoint);
        assert_eq!(text, "public_key = \"/run/phoenix-pq/self.pk\"\nsecret_key = \"/run/phoenix-pq/self.sk\"\nlisten = [\"192.0.2.2:0\"]\nverbosity = \"Quiet\"\n\n[[peers]]\npublic_key = \"/run/phoenix-pq/peer.pk\"\nendpoint = \"192.0.2.20:9999\"\nkey_out = \"/run/phoenix-pq/osk\"\n");
        let osk = "/run/phoenix-pq/osk";
        assert_eq!(parse_event("output-key peer AAAA key-file \"/run/phoenix-pq/osk\" exchanged\n", osk), Some(KeyEvent::Exchanged));
        assert_eq!(parse_event("output-key peer AAAA key-file \"/run/phoenix-pq/osk\" stale", osk), Some(KeyEvent::Stale));
        for other in ["output-key peer A key-file \"/elsewhere\" exchanged", "output-key peer A key-file \"/run/phoenix-pq/osk\" other", "noise", ""] {
            assert_eq!(parse_event(other, osk), None, "{other}");
        }
    }

    #[test]
    fn systemd_launch_is_sandboxed() {
        let dir = TempDir::new();
        let s = settings(dir.path(), Launcher::Systemd);
        let argv = launch_argv(&s, SocketAddrV4::new(Ipv4Addr::new(192, 0, 2, 20), 9999));
        assert_eq!(&argv[..7], ["systemd-run", "--quiet", "--pipe", "--collect", "--unit", UNIT, "--service-type=exec"]);
        let properties: Vec<&str> = argv.iter().zip(argv.iter().skip(1)).filter(|(a, _)| *a == "-p").map(|(_, b)| b.as_str()).collect();
        for wanted in ["DynamicUser=yes", "CapabilityBoundingSet=", "NoNewPrivileges=yes", "RestrictAddressFamilies=AF_INET", "IPAddressAllow=192.0.2.20", "IPAddressDeny=any", "ProtectSystem=strict"] {
            assert!(properties.contains(&wanted), "{wanted}");
        }
        assert!(!properties.iter().any(|p| p.starts_with("LoadCredential")));
        assert!(properties.contains(&format!("BindPaths={}/run:/run/phoenix-pq", dir.path().display()).as_str()));
        assert_eq!(&argv[argv.len() - 4..], ["--", "/opt/phoenix/bin/rosenpass", "exchange-config", "/run/phoenix-pq/config.toml"]);
        let direct = launch_argv(&settings(dir.path(), Launcher::Direct), SocketAddrV4::new(Ipv4Addr::new(192, 0, 2, 20), 9999));
        assert_eq!(direct, vec!["/opt/phoenix/bin/rosenpass".to_string(), "exchange-config".into(), format!("{}/run/config.toml", dir.path().display())]);
    }

    #[test]
    fn settings_from_target() {
        let dir = TempDir::new();
        assert!(Settings::from_config(None, dir.path()).unwrap().is_none() || Path::new(DEFAULT_BINARY).is_file());
        let binary = dir.path().join("rosenpass");
        fs::write(&binary, b"").unwrap();
        let config = json!({"binary": binary.to_string_lossy(), "launcher": "direct", "run_dir": "/run/x"});
        let s = Settings::from_config(Some(&config), dir.path()).unwrap().unwrap();
        assert_eq!((s.launcher, s.run_dir.as_path(), s.keys), (Launcher::Direct, Path::new("/run/x"), dir.path().join("pq")));
        for bad in [json!({"launcher": "sudo"}), json!({"binary": "relative"}), json!({"run_dir": "/a\"b"}), json!({"run_dir": "/top"}), json!({"run_dir": "/a/b:c"}), json!(3)] {
            assert_eq!(Settings::from_config(Some(&bad), dir.path()).unwrap_err().code(), "invalid_rosenpass_config", "{bad}");
        }
        let missing = json!({"binary": "/nonexistent/rosenpass", "launcher": "direct"});
        assert!(Settings::from_config(Some(&missing), dir.path()).unwrap().is_none());
    }

    #[test]
    fn peer_key_and_profile_checks() {
        let dir = TempDir::new();
        let s = settings(dir.path(), Launcher::Direct);
        let key = crate::runtime::tests::key();
        let text = |extra: &str| format!("[Interface]\nPrivateKey={key}\nAddress=10.5.0.2/32\n[Peer]\nPublicKey={key}\n{extra}Endpoint=192.0.2.1:51820\nAllowedIPs=0.0.0.0/0\n");
        let profile = wireguard::parse(&text("")).unwrap();
        assert_eq!(check_profile(None, &profile).unwrap_err().code(), "pq_unavailable");
        assert_eq!(check_profile(Some(&s), &profile).unwrap_err().code(), "pq_peer_key_missing");
        assert_eq!(store_peer_key(&s, &[1u8; 10]).unwrap_err().code(), "invalid_pq_public_key");
        let data = vec![7u8; PUBLIC_KEY_LEN];
        let fp = store_peer_key(&s, &data).unwrap();
        assert_eq!(fp.len(), 16);
        assert_eq!(peer_key_fingerprint(&s), Some(fp));
        use std::os::unix::fs::MetadataExt;
        assert_eq!(fs::metadata(dir.path().join("pq/peer.pk")).unwrap().mode() & 0o777, 0o644);
        assert_eq!(fs::metadata(dir.path().join("pq")).unwrap().mode() & 0o777, 0o700);
        assert!(check_profile(Some(&s), &profile).is_ok());
        let psk = text(&format!("PresharedKey={key}\n"));
        assert_eq!(check_profile(Some(&s), &wireguard::parse(&psk).unwrap()).unwrap_err().code(), "pq_static_psk_unsupported");
        let two = format!("{}[Peer]\nPublicKey={}\nEndpoint=192.0.2.2:51820\nAllowedIPs=0.0.0.0/0\n", text(""), crate::wireguard::tests::peer_key(3));
        assert_eq!(check_profile(Some(&s), &wireguard::parse(&two).unwrap()).unwrap_err().code(), "pq_single_peer_required");
        assert_ne!(random_key(), random_key());
        assert!(wireguard::key(&random_key()).is_ok());
        assert!(!expired(0.0, KEY_LIFETIME + GUARD_MARGIN) && expired(0.0, KEY_LIFETIME + GUARD_MARGIN + 1.0));
        forget_peer_key(&s).unwrap();
        forget_peer_key(&s).unwrap();
        assert_eq!(peer_key_fingerprint(&s), None);
        assert_eq!(check_profile(Some(&s), &profile).unwrap_err().code(), "pq_peer_key_missing");
    }

    /// Real systemd (PID 1) and the real daemon: tools/rust-systemd-tests.sh
    /// runs it in a disposable container, inside a unit with the sandbox of
    /// phoenix-control.service (state and run paths from the environment).
    /// A Rosenpass "server" runs as a plain child on 127.0.0.1:9999; the
    /// gateway side runs in the sandboxed transient unit. Both must derive
    /// the same key.
    #[test]
    #[ignore]
    fn systemd_unit_exchanges_keys_unprivileged() {
        use crate::runner::SystemRunner;
        let binary = PathBuf::from(std::env::var("PHOENIX_TEST_ROSENPASS").expect("PHOENIX_TEST_ROSENPASS"));
        let var = |name: &str, default: &str| PathBuf::from(std::env::var(name).unwrap_or_else(|_| default.to_string()));
        let base = var("PHOENIX_TEST_STATE", "/var/lib/phoenix-pqtest");
        let _ = fs::remove_dir_all(&base);
        fs::create_dir_all(&base).unwrap();
        let run = SystemRunner::new().unwrap();
        let settings = Settings { binary: binary.clone(), launcher: Launcher::Systemd, keys: base.join("pq"), run_dir: var("PHOENIX_TEST_RUN", "/run/phoenix-pqtest/unit") };
        let gateway = gateway_public_key(&settings, &run).unwrap();
        assert_eq!(gateway, gateway_public_key(&settings, &run).unwrap(), "generated once");
        use std::os::unix::fs::MetadataExt;
        assert_eq!(fs::metadata(base.join("pq/self.sk")).unwrap().mode() & 0o777, 0o600);
        // Server side, unsandboxed: its own keys, our public key, key output.
        let server = base.join("server");
        fs::create_dir_all(&server).unwrap();
        run.run(&[&binary.to_string_lossy(), "gen-keys", "--secret-key", &server.join("sk").to_string_lossy(), "--public-key", &server.join("pk").to_string_lossy()]).unwrap();
        fs::write(server.join("gateway.pk"), &gateway).unwrap();
        let s = server.display();
        fs::write(server.join("config.toml"), format!("public_key = \"{s}/pk\"\nsecret_key = \"{s}/sk\"\nlisten = [\"127.0.0.1:9999\"]\nverbosity = \"Quiet\"\n\n[[peers]]\npublic_key = \"{s}/gateway.pk\"\nkey_out = \"{s}/osk\"\n")).unwrap();
        let mut responder = Command::new(&binary).args(["exchange-config", &server.join("config.toml").to_string_lossy()]).stdout(Stdio::null()).spawn().unwrap();
        store_peer_key(&settings, &fs::read(server.join("pk")).unwrap()).unwrap();
        let clock: Clock = Arc::new(py::wall);
        let mut session = Session::start(&settings, &run, Ipv4Addr::LOCALHOST, SocketAddrV4::new(Ipv4Addr::LOCALHOST, 9999), &clock).unwrap();
        let mut event = None;
        for _ in 0..200 {
            event = session.pending();
            if event.is_some() {
                break;
            }
            assert!(session.alive(), "daemon exited: journalctl -u {UNIT}");
            std::thread::sleep(std::time::Duration::from_millis(100));
        }
        assert_eq!(event.map(|e| e.1), Some(KeyEvent::Exchanged));
        let key = session.read_key().unwrap();
        assert_eq!(key, py::strip(&fs::read_to_string(server.join("osk")).unwrap()), "both sides hold the same key");
        // The daemon ran under a dynamic, unprivileged UID without capabilities.
        let pid = run.run(&["systemctl", "show", "-p", "MainPID", "--value", UNIT]).unwrap().stdout;
        let status = fs::read_to_string(format!("/proc/{}/status", py::strip(&pid))).unwrap();
        let field = |name: &str| status.lines().find_map(|l| l.strip_prefix(name)).map(|v| v.split_whitespace().next().unwrap_or("").to_string()).unwrap();
        assert_ne!(field("Uid:"), "0");
        assert_eq!(field("CapEff:"), "0000000000000000");
        assert_eq!(field("NoNewPrivs:"), "1");
        // It may write its key output, nothing else of ours; no one else on
        // the host reaches the copies.
        assert_eq!(fs::metadata(settings.run_dir.join("osk")).unwrap().uid(), 0);
        assert_eq!(fs::metadata(settings.run_dir.parent().unwrap()).unwrap().mode() & 0o777, 0o700);
        session.stop(&run);
        let state = run.optional(&["systemctl", "is-active", UNIT]).unwrap().stdout;
        assert_ne!(py::strip(&state), "active");
        let _ = responder.kill();
        let _ = responder.wait();
    }
}
