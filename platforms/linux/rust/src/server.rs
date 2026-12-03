//! The gateway's own WireGuard server ("Accesso remoto"): remote devices or
//! another Phoenix connect to `phsrv0` (10.97.0.1/24) on the uplink. Per
//! peer: access to the AP/USB LANs, Internet exit through the gateway with
//! the same kill switch as its own clients (the tunnel in VPN mode, the
//! uplink in direct mode, nothing while blocked), and strict post-quantum
//! with Rosenpass (pq.rs, unit `phoenix-pq-server.service`).
//!
//! A private key generated for a client is returned once, inside its
//! configuration, and never stored. The server key and the peer list live
//! in `server-private.json` (0600). Preshared keys exist only in memory and
//! in the kernel. Return traffic towards 10.97.0.0/24 uses table 17720
//! (rule 17689), ahead of the rules that send LAN traffic into the tunnel.
use crate::error::{invalid, Error, Result};
use crate::firewall::ServerRules;
use crate::json::{self, json, Map, Value};
use crate::pq::{self, KeyEvent};
use crate::runtime::Runtime;
use crate::vault::Vault;
use crate::{ipv4, py, wireguard};
use std::collections::HashMap;
use std::net::Ipv4Addr;
use std::path::Path;
use std::sync::Arc;

pub const INTERFACE: &str = "phsrv0";
pub const SUBNET: &str = "10.97.0.0/24";
const ADDRESS: &str = "10.97.0.1/24";
const GATEWAY: &str = "10.97.0.1";
pub const MAX_PEERS: u8 = 32;
const TABLE: &str = "17720";
const RULE: &str = "17689";
/// Source rule for the Rosenpass responder on a selected uplink.
const PQ_RULE: &str = "17693";
const MARK: &str = "0x5048";
const LAN_ROUTES: &str = "192.168.9.0/24, 192.168.7.0/24";
const RETRY: f64 = 10.0;
const UPLINK_CHECK: f64 = 30.0;
const PANEL_PORT: i64 = 8443;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Peer {
    /// 1..=MAX_PEERS; address 10.97.0.(id + 1).
    pub id: u8,
    pub name: String,
    pub public_key: String,
    pub lan: bool,
    pub exit: bool,
    pub pq: bool,
}

impl Peer {
    pub fn address(&self) -> Ipv4Addr {
        Ipv4Addr::new(10, 97, 0, self.id + 1)
    }

    fn to_value(&self) -> Value {
        json!({"id": self.id, "name": self.name, "public_key": self.public_key, "lan": self.lan, "exit": self.exit, "pq": self.pq})
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Config {
    pub enabled: bool,
    pub port: u16,
    pub pq_port: u16,
    /// Host name or IPv4 written in client configurations; empty: the
    /// uplink address.
    pub endpoint: String,
    /// DNS server for clients that exit through the gateway.
    pub dns: String,
    pub private_key: String,
    pub peers: Vec<Peer>,
}

impl Default for Config {
    fn default() -> Self {
        Config { enabled: false, port: 51820, pq_port: 9999, endpoint: String::new(), dns: "1.1.1.1".into(), private_key: String::new(), peers: Vec::new() }
    }
}

fn code(code: &str) -> Error {
    Error::Invalid(code.to_string())
}

fn peer_name(value: &Value) -> Result<String> {
    let text = value.as_str().ok_or_else(|| code("invalid_peer_name"))?.trim();
    if text.is_empty() || text.chars().count() > 32 || text.chars().any(char::is_control) {
        return invalid("invalid_peer_name");
    }
    Ok(text.to_string())
}

fn port(value: &Value) -> Result<u16> {
    match value.as_i64() {
        Some(p) if (1024..=65535).contains(&p) && p != PANEL_PORT && json::is_int(value) => Ok(p as u16),
        _ => invalid("invalid_server_port"),
    }
}

fn host(value: &Value) -> Result<String> {
    let text = value.as_str().ok_or_else(|| code("invalid_server_endpoint"))?;
    if text.is_empty() {
        return Ok(String::new());
    }
    pq::endpoint_parts(&format!("{text}:1")).map(|(host, _)| host).map_err(|_| code("invalid_server_endpoint"))
}

fn dns(value: &Value) -> Result<String> {
    let text = value.as_str().ok_or_else(|| code("invalid_server_dns"))?;
    ipv4::address(text).map(|a| a.to_string()).map_err(|_| code("invalid_server_dns"))
}

fn flag(value: &Value) -> Result<bool> {
    value.as_bool().ok_or_else(|| code("invalid_server_request"))
}

fn public_key(value: &Value) -> Result<String> {
    value.as_str().and_then(|k| wireguard::key(k).ok()).ok_or_else(|| code("invalid_server_key"))
}

fn only(map: &Map<String, Value>, allowed: &[&str]) -> Result<()> {
    if map.keys().all(|k| allowed.contains(&k.as_str())) {
        Ok(())
    } else {
        invalid("invalid_server_request")
    }
}

impl Config {
    /// Stored form (validated as strictly as API input).
    pub fn from_value(value: &Value) -> Result<Config> {
        let map = json::object(value)?;
        if map.is_empty() {
            return Ok(Config::default());
        }
        only(map, &["enabled", "port", "pq_port", "endpoint", "dns", "private_key", "peers"])?;
        let field = |key: &str| json::field(map, key);
        let private_key = field("private_key")?.as_str().ok_or_else(|| code("invalid_server_key"))?;
        let mut config = Config {
            enabled: flag(field("enabled")?)?,
            port: port(field("port")?)?,
            pq_port: port(field("pq_port")?)?,
            endpoint: host(field("endpoint")?)?,
            dns: dns(field("dns")?)?,
            private_key: if private_key.is_empty() { String::new() } else { wireguard::key(private_key)? },
            peers: Vec::new(),
        };
        for item in field("peers")?.as_array().ok_or_else(|| code("invalid_server_request"))? {
            let peer = json::object(item)?;
            only(peer, &["id", "name", "public_key", "lan", "exit", "pq"])?;
            let id = json::integer(json::field(peer, "id")?, 1, MAX_PEERS as i64)? as u8;
            config.peers.push(Peer {
                id,
                name: peer_name(json::field(peer, "name")?)?,
                public_key: public_key(json::field(peer, "public_key")?)?,
                lan: flag(json::field(peer, "lan")?)?,
                exit: flag(json::field(peer, "exit")?)?,
                pq: flag(json::field(peer, "pq")?)?,
            });
        }
        config.check()?;
        Ok(config)
    }

    pub fn to_value(&self) -> Value {
        json!({
            "enabled": self.enabled, "port": self.port, "pq_port": self.pq_port, "endpoint": self.endpoint,
            "dns": self.dns, "private_key": self.private_key,
            "peers": self.peers.iter().map(Peer::to_value).collect::<Vec<_>>(),
        })
    }

    /// Cross-field rules: distinct ports, unique ids, names and keys.
    fn check(&self) -> Result<()> {
        if self.port == self.pq_port {
            return invalid("server_ports_conflict");
        }
        if self.peers.len() > MAX_PEERS as usize {
            return invalid("too_many_server_peers");
        }
        for (i, a) in self.peers.iter().enumerate() {
            for b in &self.peers[i + 1..] {
                if a.id == b.id {
                    return invalid("invalid_server_request");
                }
                if a.name.to_lowercase() == b.name.to_lowercase() {
                    return invalid("duplicate_peer_name");
                }
                if a.public_key == b.public_key {
                    return invalid("duplicate_server_peer");
                }
            }
        }
        Ok(())
    }

    pub fn rules(&self) -> ServerRules {
        let pick = |f: fn(&Peer) -> bool| self.peers.iter().filter(|p| f(p)).map(|p| p.address().to_string()).collect();
        ServerRules { interface: INTERFACE.into(), subnet: SUBNET.into(), lan: pick(|p| p.lan), exit: pick(|p| p.exit) }
    }

    /// `wg syncconf` input. Post-quantum peers carry the key in use.
    pub fn setconf(&self, psk: &HashMap<u8, String>) -> String {
        let mut text = format!("[Interface]\nPrivateKey = {}\nListenPort = {}\n", self.private_key, self.port);
        for peer in &self.peers {
            text.push_str(&format!("\n[Peer]\nPublicKey = {}\n", peer.public_key));
            if peer.pq {
                let key = psk.get(&peer.id).cloned().unwrap_or_else(pq::random_key);
                text.push_str(&format!("PresharedKey = {key}\n"));
            }
            text.push_str(&format!("AllowedIPs = {}/32\n", peer.address()));
        }
        text
    }

    /// wg-quick file for the client. Without `private_key` (the client
    /// brought its own public key) the PrivateKey line is a comment to fill.
    pub fn client_config(&self, peer: &Peer, private_key: Option<&str>, server_public: &str, host: &str) -> String {
        let mut text = format!("# Phoenix, accesso remoto: {}\n", peer.name);
        if peer.pq {
            text.push_str(&format!(
                "# Post-quantum obbligatorio: Rosenpass verso {host}:{}, con la chiave\n# pubblica Rosenpass di Phoenix (Accesso remoto, Scarica la chiave).\n",
                self.pq_port
            ));
        }
        text.push_str("[Interface]\n");
        match private_key {
            Some(key) => text.push_str(&format!("PrivateKey = {key}\n")),
            None => text.push_str("# PrivateKey = la chiave privata di questo dispositivo\n"),
        }
        text.push_str(&format!("Address = {}/32\n", peer.address()));
        if peer.exit {
            text.push_str(&format!("DNS = {}\n", self.dns));
        }
        let allowed = if peer.exit {
            "0.0.0.0/0".to_string()
        } else if peer.lan {
            format!("{GATEWAY}/32, {LAN_ROUTES}")
        } else {
            format!("{GATEWAY}/32")
        };
        text.push_str(&format!(
            "\n[Peer]\nPublicKey = {server_public}\nEndpoint = {host}:{}\nAllowedIPs = {allowed}\nPersistentKeepalive = 25\n",
            self.port
        ));
        text
    }
}

/// The preshared key now in a post-quantum peer.
#[derive(Debug, Clone)]
struct PeerKey {
    key: String,
    /// None: random key, no Rosenpass key yet.
    kind: Option<KeyEvent>,
    at: f64,
    /// Events of the current daemon already applied.
    applied: u64,
}

struct Daemon {
    session: pq::Session,
    listen: Ipv4Addr,
    rule: bool,
    /// (peer id, Rosenpass key fingerprint) it was started with.
    peers: Vec<(u8, String)>,
}

pub struct Server {
    vault: Vault,
    pub config: Config,
    public_key: String,
    keys: HashMap<u8, PeerKey>,
    daemon: Option<Daemon>,
    up: bool,
    error: String,
    retry_at: f64,
    checked_at: f64,
}

fn wg_public(run: &dyn crate::runner::Runner, private_key: &str) -> Result<String> {
    let out = run.input(&["wg", "pubkey"], &format!("{private_key}\n"))?;
    wireguard::key(py::strip(&out.stdout))
}

fn wg_private(run: &dyn crate::runner::Runner) -> Result<String> {
    wireguard::key(py::strip(&run.run(&["wg", "genkey"])?.stdout))
}

impl Server {
    pub fn load(directory: &Path) -> Result<Server> {
        let vault = Vault::named(directory, "server-private.json");
        let config = Config::from_value(&vault.load()?)?;
        Ok(Server { vault, config, public_key: String::new(), keys: HashMap::new(), daemon: None, up: false, error: String::new(), retry_at: 0.0, checked_at: 0.0 })
    }

    fn save(&self) -> Result<()> {
        self.vault.save(&self.config.to_value())
    }

    /// Server key pair, generated on first use.
    fn ensure_key(&mut self, run: &dyn crate::runner::Runner) -> Result<()> {
        if self.config.private_key.is_empty() {
            self.config.private_key = wg_private(run)?;
            self.save()?;
            self.public_key.clear();
        }
        if self.public_key.is_empty() {
            self.public_key = wg_public(run, &self.config.private_key)?;
        }
        Ok(())
    }

    /// Bring the interface, routes, forwarding and Rosenpass in line with
    /// the configuration. Any failure takes the server down (no partial
    /// forwarding) and is reported; `step` retries.
    pub fn apply(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) -> Result<()> {
        if !self.config.enabled {
            self.down(rt);
            self.error.clear();
            return Ok(());
        }
        match self.up_steps(rt, settings, now) {
            Ok(()) => {
                self.error.clear();
                Ok(())
            }
            Err(error) => {
                self.down(rt);
                self.error = error.code().into();
                self.retry_at = now + RETRY;
                Err(error)
            }
        }
    }

    fn up_steps(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) -> Result<()> {
        let run = rt.run.as_ref();
        self.ensure_key(run)?;
        let ids: Vec<u8> = self.config.peers.iter().filter(|p| p.pq).map(|p| p.id).collect();
        self.keys.retain(|id, _| ids.contains(id));
        for id in ids {
            // Strict: a random key until Rosenpass delivers one.
            self.keys.entry(id).or_insert_with(|| PeerKey { key: pq::random_key(), kind: None, at: now, applied: 0 });
        }
        if run.optional(&["ip", "link", "show", "dev", INTERFACE])?.code != 0 {
            run.run(&["ip", "link", "add", INTERFACE, "type", "wireguard"])?;
        }
        let psk: HashMap<u8, String> = self.keys.iter().map(|(id, k)| (*id, k.key.clone())).collect();
        run.input(&["wg", "syncconf", INTERFACE, "/dev/stdin"], &self.config.setconf(&psk))?;
        run.run(&["wg", "set", INTERFACE, "fwmark", if rt.selected_route() { MARK } else { "0" }])?;
        run.run(&["ip", "address", "replace", ADDRESS, "dev", INTERFACE])?;
        run.run(&["ip", "link", "set", "dev", INTERFACE, "up"])?;
        run.run(&["ip", "route", "replace", "table", TABLE, SUBNET, "dev", INTERFACE])?;
        run.optional(&["ip", "rule", "del", "priority", RULE])?;
        run.run(&["ip", "rule", "add", "priority", RULE, "lookup", TABLE])?;
        rt.set_server(Some(self.config.rules()))?;
        self.up = true;
        self.sync_daemon(rt, settings, now)
    }

    pub fn down(&mut self, rt: &Runtime) {
        self.stop_daemon(rt);
        let _ = rt.set_server(None);
        let run = rt.run.as_ref();
        let _ = run.optional(&["ip", "link", "delete", INTERFACE]);
        let _ = run.optional(&["ip", "rule", "del", "priority", RULE]);
        let _ = run.optional(&["ip", "route", "flush", "table", TABLE]);
        self.up = false;
        self.keys.clear();
    }

    fn stop_daemon(&mut self, rt: &Runtime) {
        if let Some(daemon) = self.daemon.take() {
            daemon.session.stop(rt.run.as_ref());
            if daemon.rule {
                let _ = rt.run.optional(&["ip", "rule", "del", "priority", PQ_RULE]);
            }
        }
    }

    /// Post-quantum peers that have a Rosenpass key, with its fingerprint.
    fn wanted(&self, settings: &pq::Settings) -> Vec<(u8, Vec<u8>, String)> {
        self.config
            .peers
            .iter()
            .filter(|p| p.pq)
            .filter_map(|p| pq::server_peer_key(settings, p.id).map(|key| (p.id, pq::fingerprint(&key), key)))
            .map(|(id, fp, key)| (id, key, fp))
            .collect()
    }

    /// (Re)start the responder when its peers or the uplink address changed.
    fn sync_daemon(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) -> Result<()> {
        let Some(settings) = settings else {
            self.stop_daemon(rt);
            return Ok(());
        };
        let wanted = self.wanted(settings);
        if wanted.is_empty() {
            self.stop_daemon(rt);
            return Ok(());
        }
        let listen = rt.uplink_address(&rt.names().uplink)?;
        let signature: Vec<(u8, String)> = wanted.iter().map(|(id, _, fp)| (*id, fp.clone())).collect();
        if let Some(daemon) = self.daemon.as_mut() {
            if daemon.peers == signature && daemon.listen == listen && daemon.session.alive() {
                return Ok(());
            }
        }
        self.stop_daemon(rt);
        for key in self.keys.values_mut() {
            key.applied = 0;
        }
        let run = rt.run.as_ref();
        let rule = rt.selected_route();
        if rule {
            run.optional(&["ip", "rule", "del", "priority", PQ_RULE])?;
            run.run(&["ip", "rule", "add", "priority", PQ_RULE, "from", &listen.to_string(), "lookup", "17710"])?;
        }
        let peers = wanted.into_iter().map(|(id, key, _)| pq::PeerSpec { name: id.to_string(), key, endpoint: None }).collect();
        let clock: py::Clock = Arc::new(move || now);
        let started = pq::Session::start_unit(settings, run, pq::SERVER, &settings.server_dir(), &format!("{listen}:{}", self.config.pq_port), None, peers, &clock);
        match started {
            Ok(session) => {
                self.daemon = Some(Daemon { session, listen, rule, peers: signature });
                self.checked_at = now;
                Ok(())
            }
            Err(error) => {
                if rule {
                    let _ = run.optional(&["ip", "rule", "del", "priority", PQ_RULE]);
                }
                Err(error)
            }
        }
    }

    fn set_psk(&self, rt: &Runtime, id: u8, key: &str) -> Result<()> {
        let peer = self.config.peers.iter().find(|p| p.id == id).ok_or_else(|| code("invalid_server_peer"))?;
        rt.run.input(&["wg", "set", INTERFACE, "peer", &peer.public_key, "preshared-key", "/dev/stdin"], &format!("{key}\n"))?;
        Ok(())
    }

    /// Every post-quantum peer back to a random key (no Rosenpass key valid).
    /// One supervision step (every second, from the controller's tick).
    /// Errors stay in the server status: the gateway's own VPN is unaffected.
    pub fn step(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) {
        if !self.config.enabled {
            return;
        }
        if !self.up {
            if now >= self.retry_at {
                let _ = self.apply(rt, settings, now);
            }
            return;
        }
        if let Err(error) = self.pq_step(rt, settings, now) {
            self.error = error.code().into();
        }
    }

    fn pq_step(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) -> Result<()> {
        // A lost responder restarts after RETRY. Keys already exchanged stay
        // until their Rosenpass lifetime (expiry guard below), so devices
        // re-exchange at their next rekey without an outage; nothing but
        // Rosenpass ever provides a key.
        let dead = self.daemon.as_mut().map(|d| !d.session.alive()).unwrap_or(false);
        if dead {
            self.stop_daemon(rt);
            self.retry_at = now + RETRY;
            return Err(Error::Network("pq_daemon_stopped".into()));
        }
        let restart = match &self.daemon {
            None => now >= self.retry_at,
            Some(_) => now - self.checked_at >= UPLINK_CHECK,
        };
        if restart {
            self.checked_at = now;
            if let Err(error) = self.sync_daemon(rt, settings, now) {
                self.retry_at = now + RETRY;
                return Err(error);
            }
            // Responder back (or none needed): a past daemon error is over.
            self.error.clear();
        }
        let ids: Vec<u8> = self.keys.keys().copied().collect();
        for id in ids {
            let current = self.keys[&id].clone();
            let event = self.daemon.as_ref().and_then(|d| d.session.pending_since(&id.to_string(), current.applied));
            let next = match event {
                Some((count, KeyEvent::Exchanged)) => {
                    let key = self.daemon.as_ref().map(|d| d.session.read_key_of(&id.to_string())).unwrap_or_else(|| invalid("invalid_pq_output"))?;
                    Some(PeerKey { key, kind: Some(KeyEvent::Exchanged), at: now, applied: count })
                }
                Some((count, KeyEvent::Stale)) => Some(PeerKey { key: pq::random_key(), kind: Some(KeyEvent::Stale), at: now, applied: count }),
                None if current.kind == Some(KeyEvent::Exchanged) && pq::expired(current.at, now) => {
                    Some(PeerKey { key: pq::random_key(), kind: Some(KeyEvent::Stale), applied: current.applied, at: now })
                }
                None => None,
            };
            if let Some(next) = next {
                self.set_psk(rt, id, &next.key)?;
                self.keys.insert(id, next);
            }
        }
        Ok(())
    }

    fn endpoint_host(&self, rt: &Runtime) -> Result<String> {
        if !self.config.endpoint.is_empty() {
            return Ok(self.config.endpoint.clone());
        }
        rt.uplink_address(&rt.names().uplink).map(|a| a.to_string()).map_err(|_| code("server_endpoint_unknown"))
    }

    fn peer_index(&self, value: Option<&Value>) -> Result<usize> {
        let id = value.and_then(Value::as_i64).ok_or_else(|| code("invalid_server_peer"))?;
        self.config.peers.iter().position(|p| p.id as i64 == id).ok_or_else(|| code("invalid_server_peer"))
    }

    /// `POST /api/v1/server`. Returns the new status, or for `add_peer` the
    /// peer and its configuration (private key included once, if generated).
    pub fn command(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, body: &Map<String, Value>, now: f64) -> Result<Value> {
        let action = body.get("action").and_then(Value::as_str).unwrap_or("");
        let mut next = self.config.clone();
        let mut reply = None;
        let mut removed = None;
        match action {
            "configure" => {
                only(body, &["action", "enabled", "port", "pq_port", "endpoint", "dns"])?;
                if let Some(v) = body.get("enabled") {
                    next.enabled = flag(v)?;
                }
                if let Some(v) = body.get("port") {
                    next.port = port(v)?;
                }
                if let Some(v) = body.get("pq_port") {
                    next.pq_port = port(v)?;
                }
                if let Some(v) = body.get("endpoint") {
                    next.endpoint = host(v)?;
                }
                if let Some(v) = body.get("dns") {
                    next.dns = dns(v)?;
                }
            }
            "add_peer" => {
                only(body, &["action", "name", "lan", "exit", "pq", "public_key"])?;
                if next.peers.len() >= MAX_PEERS as usize {
                    return invalid("too_many_server_peers");
                }
                let pq_peer = body.get("pq").map(flag).transpose()?.unwrap_or(false);
                if pq_peer && settings.is_none() {
                    return invalid("pq_unavailable");
                }
                let run = rt.run.as_ref();
                self.ensure_key(run)?;
                next.private_key = self.config.private_key.clone();
                let (public, private) = match body.get("public_key") {
                    Some(v) => (public_key(v)?, None),
                    None => {
                        let private = wg_private(run)?;
                        (wg_public(run, &private)?, Some(private))
                    }
                };
                if public == self.public_key {
                    return invalid("duplicate_server_peer");
                }
                let id = (1..=MAX_PEERS).find(|id| next.peers.iter().all(|p| p.id != *id)).ok_or_else(|| code("too_many_server_peers"))?;
                let peer = Peer {
                    id,
                    name: peer_name(body.get("name").unwrap_or(&Value::Null))?,
                    public_key: public,
                    lan: body.get("lan").map(flag).transpose()?.unwrap_or(true),
                    exit: body.get("exit").map(flag).transpose()?.unwrap_or(false),
                    pq: pq_peer,
                };
                next.peers.push(peer.clone());
                next.check()?;
                let host = self.endpoint_host(rt)?;
                reply = Some(json!({"peer": peer.to_value(), "config": next.client_config(&peer, private.as_deref(), &self.public_key, &host)}));
            }
            "update_peer" => {
                only(body, &["action", "id", "name", "lan", "exit", "pq"])?;
                let index = self.peer_index(body.get("id"))?;
                let peer = &mut next.peers[index];
                if let Some(v) = body.get("name") {
                    peer.name = peer_name(v)?;
                }
                if let Some(v) = body.get("lan") {
                    peer.lan = flag(v)?;
                }
                if let Some(v) = body.get("exit") {
                    peer.exit = flag(v)?;
                }
                if let Some(v) = body.get("pq") {
                    peer.pq = flag(v)?;
                    if peer.pq && settings.is_none() {
                        return invalid("pq_unavailable");
                    }
                }
                next.check()?;
            }
            "remove_peer" => {
                only(body, &["action", "id"])?;
                let index = self.peer_index(body.get("id"))?;
                removed = Some(next.peers.remove(index).id);
            }
            _ => return invalid("invalid_server_action"),
        }
        next.check()?;
        self.config = next;
        self.save()?;
        if let (Some(id), Some(settings)) = (removed, settings) {
            pq::remove_server_peer_key(settings, id)?;
        }
        self.apply(rt, settings, now)?;
        Ok(reply.unwrap_or_else(|| self.status(rt, settings, now)))
    }

    /// Rosenpass public key of a post-quantum peer (`POST /api/v1/server/pq-key`).
    pub fn set_peer_key(&mut self, rt: &Runtime, settings: Option<&pq::Settings>, id: i64, data: &[u8], now: f64) -> Result<Value> {
        let settings_ref = settings.ok_or_else(|| Error::Unavailable("pq_unavailable".into()))?;
        let index = self.peer_index(Some(&json!(id)))?;
        if !self.config.peers[index].pq {
            return invalid("server_peer_not_pq");
        }
        let fingerprint = pq::store_server_peer_key(settings_ref, self.config.peers[index].id, data)?;
        if self.up {
            if let Err(error) = self.sync_daemon(rt, settings, now) {
                self.error = error.code().into();
                self.retry_at = now + RETRY;
            }
        }
        Ok(json!({"peer_key_fingerprint": fingerprint}))
    }

    /// Non-secret status: never the server private key or preshared keys.
    pub fn status(&self, rt: &Runtime, settings: Option<&pq::Settings>, now: f64) -> Value {
        let mut live: HashMap<String, (Option<f64>, u64, u64, String)> = HashMap::new();
        if self.up {
            if let Ok(out) = rt.run.optional(&["wg", "show", INTERFACE, "dump"]) {
                // Peer lines: public, preshared (ignored), endpoint, allowed, handshake, rx, tx, keepalive.
                for line in out.stdout.lines().skip(1) {
                    let f: Vec<&str> = line.split('\t').collect();
                    if f.len() >= 7 {
                        let handshake = f[4].parse::<f64>().ok().filter(|t| *t > 0.0).map(|t| (now - t).max(0.0));
                        let endpoint = if f[2] == "(none)" { String::new() } else { f[2].to_string() };
                        live.insert(f[0].to_string(), (handshake, f[5].parse().unwrap_or(0), f[6].parse().unwrap_or(0), endpoint));
                    }
                }
            }
        }
        let peers: Vec<Value> = self
            .config
            .peers
            .iter()
            .map(|peer| {
                let (handshake, rx, tx, endpoint) = live.get(&peer.public_key).cloned().unwrap_or((None, 0, 0, String::new()));
                let mut value = peer.to_value();
                let object = value.as_object_mut().expect("object");
                object.insert("address".into(), json!(peer.address().to_string()));
                object.insert("latest_handshake_age_s".into(), json!(handshake.map(|a| a.round() as i64)));
                object.insert("connected".into(), json!(handshake.map(|a| a <= 180.0).unwrap_or(false)));
                object.insert("rx_bytes".into(), json!(rx));
                object.insert("tx_bytes".into(), json!(tx));
                object.insert("endpoint".into(), json!(if endpoint.is_empty() { Value::Null } else { json!(endpoint) }));
                if peer.pq {
                    let key = self.keys.get(&peer.id);
                    let state = match key.and_then(|k| k.kind) {
                        _ if !self.up => "stopped",
                        None => "waiting",
                        Some(kind) => kind.as_str(),
                    };
                    let exchanges = self.daemon.as_ref().map(|d| d.session.exchanges_of(&peer.id.to_string())).unwrap_or(0);
                    object.insert("pq_status".into(), json!({
                        "state": state,
                        "key_age_s": key.filter(|k| k.kind.is_some()).map(|k| (now - k.at).max(0.0).round() as i64),
                        "exchanges": exchanges,
                        "peer_key_fingerprint": settings.and_then(|s| pq::server_peer_key(s, peer.id)).map(|k| pq::fingerprint(&k)),
                    }));
                }
                value
            })
            .collect();
        json!({
            "enabled": self.config.enabled,
            "up": self.up,
            "interface": INTERFACE,
            "address": ADDRESS,
            "port": self.config.port,
            "pq_port": self.config.pq_port,
            "endpoint": self.config.endpoint,
            "dns": self.config.dns,
            "public_key": if self.public_key.is_empty() { Value::Null } else { json!(self.public_key) },
            "error": if self.error.is_empty() { Value::Null } else { json!(self.error) },
            "pq": {
                "available": settings.is_some(),
                "running": self.daemon.is_some(),
                "gateway_key_fingerprint": settings.and_then(pq::gateway_key_fingerprint),
            },
            "max_peers": MAX_PEERS,
            "peers": peers,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::fsutil::testdir::TempDir;
    use crate::runner::{ok, FakeRunner};
    use crate::runtime::tests::{clock, key, names};

    fn key_n(n: u8) -> String {
        crate::wireguard::tests::peer_key(n)
    }

    /// Fake system: `wg genkey` returns distinct keys, `wg pubkey` a key
    /// derived from its input; the uplink has 192.0.2.2.
    fn runner() -> Arc<FakeRunner> {
        let counter = std::sync::atomic::AtomicU8::new(40);
        Arc::new(FakeRunner::with(move |argv, input| {
            let argv: Vec<&str> = argv.iter().map(String::as_str).collect();
            match argv.as_slice() {
                ["wg", "genkey"] => ok(&format!("{}\n", key_n(counter.fetch_add(1, std::sync::atomic::Ordering::SeqCst)))),
                ["wg", "pubkey"] => {
                    let private = input.unwrap_or("").trim();
                    let byte = base64::Engine::decode(&base64::engine::general_purpose::STANDARD, private).unwrap()[0];
                    ok(&format!("{}\n", key_n(byte.wrapping_add(100))))
                }
                ["ip", "-j", "address", "show", "dev", _] => ok(r#"[{"addr_info":[{"family":"inet","local":"192.0.2.2","prefixlen":24}]}]"#),
                ["ip", "link", "show", "dev", "phsrv0"] => crate::runner::exit(1),
                _ => ok(""),
            }
        }))
    }

    fn runtime(run: Arc<FakeRunner>) -> Runtime {
        Runtime::new(&names(), run, clock(0.0)).unwrap()
    }

    #[test]
    fn config_roundtrip_and_validation() {
        let mut config = Config::default();
        assert_eq!(Config::from_value(&json!({})).unwrap(), config);
        config.private_key = key();
        config.peers.push(Peer { id: 1, name: "Laptop".into(), public_key: key_n(1), lan: true, exit: false, pq: false });
        config.peers.push(Peer { id: 3, name: "Phoenix 2".into(), public_key: key_n(2), lan: false, exit: true, pq: true });
        assert_eq!(Config::from_value(&config.to_value()).unwrap(), config);
        let mut dup = config.clone();
        dup.peers[1].name = "laptop".into();
        assert_eq!(Config::from_value(&dup.to_value()).unwrap_err().code(), "duplicate_peer_name");
        let mut same = config.clone();
        same.pq_port = same.port;
        assert_eq!(Config::from_value(&same.to_value()).unwrap_err().code(), "server_ports_conflict");
        let mut extra = config.to_value();
        extra["x"] = json!(1);
        assert_eq!(Config::from_value(&extra).unwrap_err().code(), "invalid_server_request");
        for bad in [json!(80), json!(8443), json!(65536), json!("51820"), json!(51820.5)] {
            assert_eq!(port(&bad).unwrap_err().code(), "invalid_server_port", "{bad}");
        }
        for bad in [json!(""), json!("a\nb"), json!("x".repeat(33)), json!(1)] {
            assert_eq!(peer_name(&bad).unwrap_err().code(), "invalid_peer_name", "{bad}");
        }
        assert_eq!(host(&json!("VPN.example.org")).unwrap(), "vpn.example.org");
        assert_eq!(host(&json!("a b")).unwrap_err().code(), "invalid_server_endpoint");
        assert_eq!(dns(&json!("1.1.1")).unwrap_err().code(), "invalid_server_dns");
        assert_eq!(config.peers[1].address(), Ipv4Addr::new(10, 97, 0, 4));
    }

    #[test]
    fn texts_never_mix_keys() {
        let mut config = Config { private_key: key(), ..Config::default() };
        config.peers.push(Peer { id: 1, name: "Laptop".into(), public_key: key_n(1), lan: true, exit: false, pq: false });
        config.peers.push(Peer { id: 2, name: "Phoenix".into(), public_key: key_n(2), lan: false, exit: true, pq: true });
        let mut psk = HashMap::new();
        psk.insert(2u8, key_n(9));
        let text = config.setconf(&psk);
        assert_eq!(text, format!("[Interface]\nPrivateKey = {}\nListenPort = 51820\n\n[Peer]\nPublicKey = {}\nAllowedIPs = 10.97.0.2/32\n\n[Peer]\nPublicKey = {}\nPresharedKey = {}\nAllowedIPs = 10.97.0.3/32\n", key(), key_n(1), key_n(2), key_n(9)));
        let lan = config.client_config(&config.peers[0], Some(&key_n(7)), &key_n(8), "192.0.2.2");
        assert!(lan.contains(&format!("PrivateKey = {}\nAddress = 10.97.0.2/32\n\n[Peer]\nPublicKey = {}\nEndpoint = 192.0.2.2:51820\nAllowedIPs = 10.97.0.1/32, 192.168.9.0/24, 192.168.7.0/24\n", key_n(7), key_n(8))));
        assert!(!lan.contains("DNS") && !lan.contains(&key()), "never the server's private key");
        let exit = config.client_config(&config.peers[1], None, &key_n(8), "vpn.example.org");
        assert!(exit.contains("# PrivateKey = ") && exit.contains("DNS = 1.1.1.1\n") && exit.contains("AllowedIPs = 0.0.0.0/0\n"));
        assert!(exit.contains("Rosenpass verso vpn.example.org:9999"));
        // The client file imports into another Phoenix once the key is filled in.
        let filled = exit.replace("# PrivateKey = la chiave privata di questo dispositivo", &format!("PrivateKey = {}", key_n(7)));
        assert!(crate::wireguard::parse(&filled).is_ok());
        assert_eq!(config.rules().lan, vec!["10.97.0.2".to_string()]);
        assert_eq!(config.rules().exit, vec!["10.97.0.3".to_string()]);
    }

    #[test]
    fn commands_bring_the_server_up_and_down() {
        let dir = TempDir::new();
        let run = runner();
        let rt = runtime(run.clone());
        rt.block(&crate::runtime::tests::base()).unwrap();
        let mut server = Server::load(dir.path()).unwrap();
        let body = |v: Value| v.as_object().unwrap().clone();
        assert_eq!(server.command(&rt, None, &body(json!({"action": "nope"})), 0.0).unwrap_err().code(), "invalid_server_action");
        assert_eq!(server.command(&rt, None, &body(json!({"action": "configure", "port": 9999})), 0.0).unwrap_err().code(), "server_ports_conflict");
        let status = server.command(&rt, None, &body(json!({"action": "configure", "enabled": true, "port": 51830})), 0.0).unwrap();
        assert_eq!(status["up"], true);
        assert_eq!(status["port"], 51830);
        assert!(status["public_key"].is_string());
        let argvs: Vec<String> = run.argvs().iter().map(|a| a.join(" ")).collect();
        for expected in [
            "ip link add phsrv0 type wireguard",
            "wg syncconf phsrv0 /dev/stdin",
            "wg set phsrv0 fwmark 0",
            "ip address replace 10.97.0.1/24 dev phsrv0",
            "ip link set dev phsrv0 up",
            "ip route replace table 17720 10.97.0.0/24 dev phsrv0",
            "ip rule add priority 17689 lookup 17720",
        ] {
            assert!(argvs.contains(&expected.to_string()), "{expected}");
        }
        assert!(argvs.iter().all(|a| !a.contains(&server.config.private_key)), "keys only on stdin");
        // A generated client key is returned once and never stored.
        assert_eq!(server.command(&rt, None, &body(json!({"action": "add_peer", "name": "Telefono", "pq": true})), 0.0).unwrap_err().code(), "pq_unavailable");
        let added = server.command(&rt, None, &body(json!({"action": "add_peer", "name": "Telefono", "exit": true})), 0.0).unwrap();
        let config = added["config"].as_str().unwrap();
        let private = config.lines().find_map(|l| l.strip_prefix("PrivateKey = ")).unwrap().to_string();
        assert!(config.contains("Endpoint = 192.0.2.2:51830") && config.contains("Address = 10.97.0.2/32"));
        let stored = std::fs::read_to_string(dir.path().join("server-private.json")).unwrap();
        assert!(!stored.contains(&private), "client private key stored");
        let ruleset = run.calls.lock().unwrap().iter().filter(|c| c.argv[..2] == ["nft", "-f"]).last().unwrap().input.clone().unwrap();
        assert!(ruleset.contains("iifname \"phsrv0\" oifname { \"wlan0\", \"usb0\" } ip saddr { 10.97.0.2 } counter accept"), "{ruleset}");
        assert!(!ruleset.contains("oifname \"end0\" ip saddr { 10.97"), "blocked: no exit");
        let own = server.command(&rt, None, &body(json!({"action": "add_peer", "name": "PC", "public_key": key_n(5), "lan": false})), 0.0).unwrap();
        assert!(own["config"].as_str().unwrap().contains("# PrivateKey = ") && own["config"].as_str().unwrap().contains("AllowedIPs = 10.97.0.1/32\n"));
        assert_eq!(server.command(&rt, None, &body(json!({"action": "add_peer", "name": "pc", "public_key": key_n(6)})), 0.0).unwrap_err().code(), "duplicate_peer_name");
        assert_eq!(server.command(&rt, None, &body(json!({"action": "add_peer", "name": "Altro", "public_key": key_n(5)})), 0.0).unwrap_err().code(), "duplicate_server_peer");
        let reloaded = Server::load(dir.path()).unwrap();
        assert_eq!(reloaded.config.peers.len(), 2);
        let status = server.command(&rt, None, &body(json!({"action": "update_peer", "id": 1, "exit": false})), 0.0).unwrap();
        assert_eq!(status["peers"][0]["exit"], false);
        let status = server.command(&rt, None, &body(json!({"action": "remove_peer", "id": 1})), 0.0).unwrap();
        assert_eq!(status["peers"].as_array().unwrap().len(), 1);
        let text = json::dumps(&status);
        assert!(!text.contains(&server.config.private_key), "status leaks the server key");
        let status = server.command(&rt, None, &body(json!({"action": "configure", "enabled": false})), 0.0).unwrap();
        assert_eq!(status["up"], false);
        let argvs: Vec<String> = run.argvs().iter().map(|a| a.join(" ")).collect();
        assert!(argvs.contains(&"ip link delete phsrv0".to_string()) && argvs.contains(&"ip rule del priority 17689".to_string()));
        assert!(rt.state().server.is_none());
    }

    /// Rosenpass stand-in: writes `key` to every key_out of its
    /// configuration and reports each as exchanged, then stays alive.
    fn fake_rosenpass(dir: &TempDir, key: &str) -> pq::Settings {
        use std::os::unix::fs::PermissionsExt;
        let script = dir.path().join("rosenpass");
        std::fs::write(&script, format!("#!/bin/sh\nfor out in $(sed -n 's/^key_out = \"\\(.*\\)\"$/\\1/p' \"$2\"); do\n  printf '%s' '{key}' > \"$out\"\n  echo \"output-key peer X key-file \\\"$out\\\" exchanged\"\ndone\nexec sleep 30\n")).unwrap();
        std::fs::set_permissions(&script, std::fs::Permissions::from_mode(0o755)).unwrap();
        let keys = dir.path().join("pq");
        std::fs::create_dir(&keys).unwrap();
        std::fs::set_permissions(&keys, std::fs::Permissions::from_mode(0o700)).unwrap();
        crate::fsutil::write_private(&keys.join("self.sk"), &[1u8; pq::SECRET_KEY_LEN]).unwrap();
        std::fs::write(keys.join("self.pk"), vec![2u8; pq::PUBLIC_KEY_LEN]).unwrap();
        pq::Settings { binary: script, launcher: pq::Launcher::Direct, keys, run_dir: dir.path().join("run") }
    }

    #[test]
    fn post_quantum_peers_take_only_rosenpass_keys() {
        let dir = TempDir::new();
        let settings = fake_rosenpass(&dir, &key_n(77));
        let run = runner();
        let rt = runtime(run.clone());
        rt.block(&crate::runtime::tests::base()).unwrap();
        let mut server = Server::load(dir.path()).unwrap();
        let body = |v: Value| v.as_object().unwrap().clone();
        server.command(&rt, Some(&settings), &body(json!({"action": "configure", "enabled": true})), 0.0).unwrap();
        let added = server.command(&rt, Some(&settings), &body(json!({"action": "add_peer", "name": "Phoenix 2", "pq": true, "exit": true, "public_key": key_n(5)})), 0.0).unwrap();
        assert!(added["config"].as_str().unwrap().contains("Rosenpass verso 192.0.2.2:9999"));
        // No Rosenpass key yet: a random preshared key, no daemon.
        let syncconf = run.calls.lock().unwrap().iter().filter(|c| c.argv[..2] == ["wg", "syncconf"]).last().unwrap().input.clone().unwrap();
        assert!(syncconf.contains(&format!("PublicKey = {}\nPresharedKey = ", key_n(5))));
        let status = server.status(&rt, Some(&settings), 0.0);
        assert_eq!((status["peers"][0]["pq_status"]["state"].clone(), status["pq"]["running"].clone()), (json!("waiting"), json!(false)));
        assert_eq!(server.set_peer_key(&rt, Some(&settings), 9, &[4u8; pq::PUBLIC_KEY_LEN], 1.0).unwrap_err().code(), "invalid_server_peer");
        let fp = server.set_peer_key(&rt, Some(&settings), 1, &[4u8; pq::PUBLIC_KEY_LEN], 1.0).unwrap();
        assert_eq!(fp["peer_key_fingerprint"].as_str().unwrap().len(), 16);
        assert!(server.status(&rt, Some(&settings), 1.0)["pq"]["running"] == json!(true));
        let applied = |run: &FakeRunner, key: &str| {
            run.calls.lock().unwrap().iter().any(|c| c.argv == ["wg", "set", "phsrv0", "peer", &key_n(5), "preshared-key", "/dev/stdin"] && c.input.as_deref() == Some(&format!("{key}\n")))
        };
        for _ in 0..100 {
            server.step(&rt, Some(&settings), 2.0);
            if applied(&run, &key_n(77)) {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(50));
        }
        assert!(applied(&run, &key_n(77)), "exchanged key not applied");
        let status = server.status(&rt, Some(&settings), 12.0);
        assert_eq!(status["peers"][0]["pq_status"]["state"], "exchanged");
        assert_eq!(status["peers"][0]["pq_status"]["key_age_s"], 10);
        assert!(!json::dumps(&status).contains(&key_n(77)), "preshared key in the status");
        // No renewal within Rosenpass's lifetime: back to a random key.
        let before = run.argvs().len();
        server.step(&rt, Some(&settings), 2.0 + pq::KEY_LIFETIME + 11.0);
        let after: Vec<_> = run.calls.lock().unwrap()[before..].iter().filter(|c| c.argv.len() > 3 && c.argv[..3] == ["wg", "set", "phsrv0"]).map(|c| c.input.clone().unwrap()).collect();
        assert_eq!(after.len(), 1);
        assert_ne!(after[0], format!("{}\n", key_n(77)));
        assert_eq!(server.status(&rt, Some(&settings), 200.0)["peers"][0]["pq_status"]["state"], "stale");
        // Removing the peer stops the daemon and drops its Rosenpass key.
        let status = server.command(&rt, Some(&settings), &body(json!({"action": "remove_peer", "id": 1})), 201.0).unwrap();
        assert_eq!(status["pq"]["running"], false);
        assert!(pq::server_peer_key(&settings, 1).is_none());
        server.down(&rt);
    }

    #[test]
    fn failed_setup_leaves_no_forwarding() {
        let dir = TempDir::new();
        let run = Arc::new(FakeRunner::with(|argv, _| {
            let argv: Vec<&str> = argv.iter().map(String::as_str).collect();
            match argv.as_slice() {
                ["wg", "genkey"] => ok(&format!("{}\n", key())),
                ["wg", "pubkey"] => ok(&format!("{}\n", key_n(1))),
                ["ip", "address", "replace", ..] => crate::runner::exit(2),
                _ => ok(""),
            }
        }));
        let rt = runtime(run.clone());
        rt.block(&crate::runtime::tests::base()).unwrap();
        let mut server = Server::load(dir.path()).unwrap();
        let body = json!({"action": "configure", "enabled": true});
        assert!(server.command(&rt, None, body.as_object().unwrap(), 5.0).is_err());
        assert!(rt.state().server.is_none());
        let status = server.status(&rt, None, 5.0);
        assert_eq!((status["enabled"].clone(), status["up"].clone()), (json!(true), json!(false)));
        assert!(!status["error"].as_str().unwrap().is_empty());
        // Retried by the supervision step after the backoff.
        let before = run.argvs().len();
        server.step(&rt, None, 6.0);
        assert_eq!(run.argvs().len(), before);
        server.step(&rt, None, 5.0 + RETRY);
        assert!(run.argvs().len() > before);
    }
}
