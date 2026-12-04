# Stato API Linux rispetto a ESP32

| Endpoint | Stato |
|---|---|
| GET / e asset | UI condivisa, HTTPS loopback nel deployment separato |
| GET status | Dati kernel reali solo con runtime inizializzato; altrimenti 503 |
| GET/POST policy | Validazione, revisione, persistenza, compilazione/applicazione nft |
| GET vpn | Stato e countdown; nessuna chiave |
| POST vpn | Comandi asincroni (202), un comando alla volta |
| GET vpn/history | SQLite, ultime 8 ore, paginazione |
| GET capabilities | Funzioni disponibili esplicite |
| GET preflight | Inventario read-only |
| POST uplink, wifi | 202 asincrono, solo con configurazione target esplicita; rete bloccata in transizione |
| GET wifi/scan | NetworkManager, percentuale segnale; non dBm inventati; rifiutato sulla radio AP attiva |
| GET/POST firmware | Stato e upload binario .phx firmato, solo con chiave fidata provisionata |
| GET healthz | Readiness e identità release, loopback senza token; usato per rollback |

Azioni VPN: wireguard, nordvpn, connect, disconnect, direct, forget, rotate,
catalog_test, verify_exit. Verifica IP vincolata a phwg0, senza proxy ambiente
o fallback in chiaro. NordVPN API/account NON provati con un abbonamento Linux.

Divergenze: al riavvio (anche dopo un aggiornamento) torna solo una VPN
lasciata attiva (`resume` in GET vpn, salvato con il profilo), passando dal
blocco fino all'handshake; la modalità diretta non viene ripresa, a
differenza di ESP32; un profilo post-quantum senza Rosenpass resta bloccato;
ritentativi automatici con backoff 5–60 secondi, senza fallback geografico. Contatori riferiti al ruleset
corrente e azzerati quando viene sostituito. `heap_free` riporta MemAvailable
Linux per compatibilità UI, non heap embedded. `malformed_counter_available`
è false; UI mostra Non disponibile. Stato link AP non prova associazione client.
Il supporto USB non è dedotto dalla sola presenza del controller.

Autenticazione Bearer 64 hex; Host e Origin limitati all’endpoint HTTPS loopback.
Frontend UID phoenix-web; RPC Unix con SO_PEERCRED e operazioni allowlisted.
La CLI di sviluppo conserva HTTP loopback, senza abilitare il deployment di rete.
Errore 503 senza runtime, 501 per POST non implementati, 404 per GET sconosciuti.
Gli errori non includono stdout/stderr dei comandi o payload delle richieste.

L'hotspot è ora configurabile al bootstrap con access_point in target.json.
POST wifi/STA usa l’adattatore NetworkManager opt-in; non prova il funzionamento della radio fisica. Richieste VPN malformate sono rifiutate prima di
mutare la rete; un errore diagnostico non interrompe il tunnel esistente.

Gli aggiornamenti riguardano solo l’applicazione, non OS/bootloader: deploy/UPDATES.md.
DNS e API NordVPN sono ora vincolati all’uplink scelto, senza dipendenza da Ethernet.
I servizi OS restano separati: vedere deploy/README.md.

## Speedtest (Linux, capability `speedtest`)

- GET /api/v1/speedtest: ultima misura in memoria, percorso, endpoint,
  download_mbps, download_mb, measurement_seconds, streams, engine, picco termico.
  upload_mbps e ping_ms sono null: non misurati. Si azzera al riavvio.
- POST /api/v1/speedtest con `{"action":"start"}` o `{"action":"cancel"}`:
  autenticazione e protezioni Host/Origin; un solo lavoro, cooldown 60 secondi,
  quattro trasferimenti HTTPS nativi curl di 10 secondi, limite totale 20 secondi,
  stop a 75 °C. Annullamento/errore terminano tutti i processi figli.
- Richiede curl, non speedtest-cli. Endpoint fisso speedtest3.serverius.net,
  nessun proxy, redirect, retry o configurazione .curlrc. Verifica TLS attiva.
  Risposte diverse da HTTP 200, errori o stream vuoti invalidano il risultato.
  Timeout al termine dei 10 secondi è previsto e conteggia i byte ricevuti.
- VPN richiede handshake; diretto solo se già abilitato. `--interface if!NOME`
  impone il device senza fallback. Policy routing oif phwg0 usa tabella 17700;
  oif uplink selezionato usa 17710, regola 17691 rimossa allo shutdown.
  DNS iniziale usa il resolver OS. Nessuna modifica al routing del Mac.
- Cambi/rotazione serializzati; misura traffico originato dal gateway, non
  forwarding client. Include avvio/TLS e dipende da percorso/server: non è
  un massimo garantito. ESP32 non espone la capability; UI nascosta.

## USB Ethernet, 14 novembre 2026

Gadget ECM/NCM e DHCP implementati come provisioning target opt-in, senza nuova
API remota per configfs/VBUS. Le policy `ingress=usb` e il routing VPN esistenti
sono riutilizzati. Accesso web ancora HTTPS loopback/SSH. Nessuna prova fisica
USB/macOS o velocità dichiarata; vedere `deploy/USB_ETHERNET.md`.

## Login password HTTPS Linux (2026-11-15)

GET /api/v1/auth/status; POST /api/v1/auth/login {password},
/auth/password {current_password,new_password}, /auth/logout {}. POST richiede
Origin HTTPS esatto; cookie Secure/HttpOnly/Strict. Errori password: 401;
lockout: 429 con retry_after e Retry-After. Sessione iniziale limitata al cambio.
Token tecnico solo loopback; ESP32 conserva autenticazione Bearer preesistente.
Vedere deploy/USB_ADMIN.md.

## Hotspot Linux (2026-11-15)

Capability hotspot_configuration; GET/POST /api/v1/hotspot. POST enabled, ssid,
password (vuota conserva). Stato desiderato separato da active/radio_state;
password mai restituita. Gestione serializzata, rollback su errore e file
privato persistente. USB non riavviata per modifiche AP. ESP32 non espone
queste API: controlli nascosti per capability. Vedere deploy/HOTSPOT.md.

Status opzionale Linux temperature_c (massimo sensori interni, null se assente).
Speedtest: download_mbps e upload_mbps da server distinti; upload_error separato
per preservare un download valido in caso di upload indisponibile. Nessuna
misura ping, nessun fallback di percorso. Dati sintetici soltanto in upload.

## Import WireGuard esteso (Linux, capability `wireguard_import: "extended"`, 2026-11-19)

Divergenza dal parser ESP32 (`shared/phoenix_core/wg_profile.c`, invariato).
`POST /api/v1/vpn {"action":"wireguard","profile":TEXT}` accetta qualunque
profilo client wg/wg-quick fino a 8 KiB (limite dettato dai 16 KiB del corpo
JSON) con 1–16 sezioni `[Peer]`:

- nomi di sezione e chiave senza distinzione maiuscole/minuscole; BOM, CRLF e
  commenti `#`; `Address`, `DNS` e `AllowedIPs` ripetibili o separati da virgole;
- `Address`: primo IPv4 usato (senza prefisso = /32, /0 rifiutato); altri IPv4
  e tutti gli IPv6 ignorati; almeno un IPv4 obbligatorio;
- `DNS` facoltativo: fino a 3 IPv4 distribuiti via DHCP ad AP/USB; IPv6 e domini
  di ricerca ignorati; nessun IPv4 → 1.1.1.1 raggiunto attraverso il tunnel;
- `MTU` 1280–1500 (default 1380); `PresharedKey` applicata;
- `PersistentKeepalive` 0–65535 o `off`, ma a `wg` arriva sempre un
  keepalive (dal 2026-11-25, divergenza da wg-quick e dal parser precedente):
  assente, 0 o `off` → 25 s; oltre 60 s → 60 s; 1–60 s invariato. Motivo:
  lo stato "connesso" dipende dall'handshake ≤ 180 s del gruppo di uscita e
  WireGuard fa l'handshake solo se ha qualcosa da inviare; senza keepalive un
  gateway senza traffico dei client non risultava mai connesso e veniva
  riconnesso in ciclo (riprodotto sulla ROCK). Con K > 60 l'età dell'handshake
  di un peer inattivo arriva a ceil(120/K)·K s e può superare 180 s. Il valore
  scritto nel profilo resta quello salvato;
- `Endpoint` IPv4:porta o nome:porta (RFC 1123). Il nome viene risolto a ogni
  connessione/riconnessione con DoH autenticato verso 1.1.1.1 vincolato
  all'uplink scelto (come l'API NordVPN), mai con il resolver di sistema né
  passato a `wg`. Errore → stato `endpoint_resolution_failed`, traffico
  bloccato, ritentativi con il backoff esistente. Endpoint IPv6 rifiutato;
- `AllowedIPs`: reti IPv4 passate a `wg setconf` così come sono, IPv6 ignorate,
  almeno una rete IPv4. Se non coprono tutto IPv4 (tunnel parziale) Phoenix
  continua a instradare tutto il traffico dei client in `phwg0`: le
  destinazioni fuori da `AllowedIPs` vengono scartate, mai inviate in chiaro.
  Se un DNS distribuito ai client (compreso il ripiego 1.1.1.1) è fuori da
  tutte le `AllowedIPs`, il profilo è accettato con la nota
  `dns_outside_allowed_ips` (le richieste DNS verrebbero bloccate);
- più `[Peer]` (dal 2026-11-19): chiavi pubbliche distinte
  (`duplicate_peer`), ognuno con `Endpoint` e almeno un `AllowedIPs` IPv4.
  Peer con insiemi IPv4 di `AllowedIPs` identici formano un **gruppo di
  failover** (ordine del file): in `wg` c'è un solo membro per gruppo; se il
  membro in uso non ha un handshake recente (≤ 180 s) per 30 s dalla sua
  attivazione, il gruppo passa al successivo (`wg set peer … remove` +
  `wg addconf` da stdin, gli altri gruppi non vengono toccati, il nome
  dell'endpoint viene risolto di nuovo). Gruppi con reti diverse sono usati
  insieme come wg-quick (contenimento ammesso, es. 0.0.0.0/0 e 10.0.0.0/8);
  gruppi che condividono solo alcune reti identiche →
  `allowed_ips_partial_overlap`. Connesso = almeno un membro con handshake e,
  se un gruppo copre tutto IPv4 (uscita Internet), il suo membro in uso ha
  l'handshake. Quando tutti i membri del gruppo di uscita hanno fallito si
  applica la regola esistente: blocco e riconnessione completa con backoff.
  Gli altri gruppi continuano a ruotare; il loro traffico, finché non hanno
  handshake, viene scartato da WireGuard. Kill switch invariato;
- `ListenPort`, `FwMark`, `Table`, `SaveConfig`, `PreUp`, `PostUp`, `PreDown`,
  `PostDown` accettati ma **mai eseguiti o applicati**; altre chiavi sconosciute
  rifiutate.

Risposte: profilo rifiutato → 400 `{"error": CODICE}` con codice specifico
(`duplicate_peer`, `allowed_ips_partial_overlap`, `too_many_peers`,
`ipv6_endpoint_unsupported`,
`ipv4_address_required`, `ipv4_allowed_ips_required`, `invalid_endpoint`,
`invalid_key`, `invalid_dns`, `invalid_number`, `invalid_section`,
`unknown_or_duplicate_field`, `missing_profile_fields`, …) senza toccare il
tunnel attivo; accettato → 202 `{"accepted": true, "profile_notes": [...],
"profile_details": {...}}`. `GET /api/v1/vpn` riporta `profile_notes` e
`profile_details` del profilo salvato e, per i profili WireGuard personalizzati,
`peers`: per ogni peer in ordine di file `{group, public_key_fingerprint
(primi 8 caratteri della chiave pubblica), endpoint (come scritto),
address (IP risolto del membro in uso o null), allowed_ips, active,
latest_handshake_age_s, connected}`. `endpoint` resta quello del membro in
uso del gruppo di uscita (altrimenti del primo gruppo); lo storico registra
quell'endpoint. Note: `ignored_ipv6`, `ignored_hooks`, `dns_fallback`,
`dns_search_ignored`, `dns_truncated`, `split_allowed_ips`,
`extra_addresses`, `hostname_endpoint`, `dns_outside_allowed_ips`
(`profile_details.dns_outside_allowed_ips`: elenco dei server),
`multiple_peers` (`profile_details.multiple_peers`: `{peers, groups}`).
Nessuna nota o errore contiene chiavi. Profili accettati dal parser precedente
restano identici (test di parità). RPC interna: metodo `wireguard_check` (dry
run, nessuna scrittura).


## WireGuard post-quantum con Rosenpass (Linux, capability `pq_rosenpass`, 2026-12-03)

Modalità rigorosa: la PresharedKey di WireGuard è sempre e soltanto l’ultima
chiave scambiata da Rosenpass v0.2.3 (Classic McEliece 460896 + Kyber), rinnovata
ogni 2 minuti. Senza chiave valida il tunnel non fa handshake e il kill switch
resta attivo: nessun ripiego sul solo WireGuard. Il server deve eseguire
Rosenpass con la chiave pubblica di Phoenix come peer.

| Endpoint | Stato |
|---|---|
| GET vpn/pq/public-key | Chiave pubblica Rosenpass del gateway, `application/octet-stream`, 524160 byte, allegato `phoenix-rosenpass.pk`; generata al primo uso in state/pq |
| POST vpn/pq/peer-key | Chiave pubblica del server, `application/octet-stream`, esattamente 524160 byte; 411 senza Content-Length; rifiutata con un comando VPN in corso |

`POST /api/v1/vpn {"action":"wireguard","profile":TEXT,"pq":{"endpoint":"host:porta"}}`
abilita la modalità. Il profilo deve avere un solo `[Peer]` e nessuna
PresharedKey. Errori sincroni: `pq_unavailable`, `pq_peer_key_missing`,
`pq_static_psk_unsupported`, `pq_single_peer_required`,
`invalid_pq_endpoint`, `invalid_pq_config`, `invalid_pq_public_key`. Errori del
supervisore (stato VPN, traffico bloccato, nuovo tentativo con backoff):
`pq_daemon_stopped`, `pq_daemon_start_failed`,
`pq_endpoint_route_not_selected_uplink`, `invalid_pq_key_file`,
`invalid_pq_output`.

`GET /api/v1/vpn` aggiunge `pq` per i profili WireGuard in questa modalità:
`{endpoint, available, state: waiting|exchanged|stale|stopped, key_age_s,
exchanges, gateway_key_fingerprint, peer_key_fingerprint}`. Le impronte sono i
primi 16 caratteri esadecimali dello SHA-256 della chiave pubblica; nessuna
chiave segreta o PSK è esposta.

Comportamento:
- all’avvio il peer riceve una PSK casuale; ogni evento `exchanged` di
  Rosenpass viene applicato con `wg set … preshared-key /dev/stdin`;
- una chiave più vecchia di 190 s (180 s di Rosenpass + 10 s di margine) e
  ogni evento `stale` la sostituiscono con una PSK casuale;
- se il daemon termina: PSK casuale, blocco, errore `pq_daemon_stopped`,
  nuovo tentativo;
- Rosenpass ascolta sull’IP dell’uplink scelto; l’endpoint deve essere
  instradato sull’uplink scelto (`ip route get … from IP`), con la regola di
  sorgente 17692 quando l’uplink è selezionato esplicitamente;
- il daemon gira nell’unità transitoria `phoenix-pq.service` (systemd-run):
  DynamicUser, nessuna capability, NoNewPrivileges, solo AF_INET verso l’IP
  dell’endpoint (IPAddressAllow), filtro @system-service, 64 MiB, 8 task.
  Dettagli e requisiti: deploy/README.md.

La capability è vera solo se `/opt/phoenix/bin/rosenpass` (bundle costruito con
`--rosenpass`) esiste e systemd è in esecuzione; la configurazione facoltativa
`rosenpass` in target.json (`binary`, `launcher: systemd|direct`, `run_dir`)
serve ai test. Il launcher `direct` (figlio del worker, senza sandbox) è solo per
container di test.

Divergenze: ESP32 non supporta Rosenpass (chiavi McEliece da 512 KiB e
handshake a memoria/CPU non compatibili con il firmware attuale); non espone la
capability e la UI nasconde l’opzione. NordVPN e profili con più peer non sono
supportati in modalità post-quantum. `forget` rimuove la chiave pubblica del
server; la coppia di chiavi del gateway resta in state/pq (identità del
dispositivo già installata sui server) finché non viene cancellata a mano. La
sua impronta è nello stato, per confrontarla con quella installata sul server.

## Accesso remoto: Phoenix come server WireGuard (Linux, capability `vpn_server`, 2026-12-03)

Phoenix accetta dispositivi WireGuard (telefono, portatile, un altro Phoenix
come client) sull’interfaccia `phsrv0`, rete 10.97.0.0/24, gateway
10.97.0.1, al massimo 32 dispositivi (indirizzo 10.97.0.(id+1)). Ogni
dispositivo ha due permessi: `lan` (reti di Phoenix 192.168.9.0/24 e
192.168.7.0/24, in ogni modalità) ed `exit` (Internet attraverso Phoenix,
con NAT, solo come esce Phoenix: tunnel VPN in modalità VPN, uplink in
modalità diretta, niente in modalità bloccata; nessun ripiego diretto se il
tunnel cade). Le reti di Phoenix non possono aprire connessioni verso i
dispositivi. Phoenix non filtra il traffico in ingresso al gateway: i servizi
dell’host in ascolto su tutti gli indirizzi (per esempio SSH) sono
raggiungibili dai dispositivi come dalla LAN; il pannello resta su 127.0.0.1.

| Endpoint | Stato |
|---|---|
| GET server | Stato: `enabled, up, interface, address, port, pq_port, endpoint, dns, public_key, error, pq{available, running, gateway_key_fingerprint}, max_peers, peers[]` |
| POST server | `{"action": configure\|add_peer\|update_peer\|remove_peer, …}`; 200 con lo stato (per `add_peer`: `{peer, config}`), 400 validazione, 502 configurazione di rete fallita, 409 comando VPN in corso |
| POST server/pq-key?peer=ID | Chiave pubblica Rosenpass del dispositivo, `application/octet-stream`, esattamente 524160 byte |

Azioni:
- `configure`: `enabled` (bool), `port` e `pq_port` (UDP 1024–65535, diverse
  fra loro e da 8443; predefinite 51820 e 9999), `endpoint` (nome host o IPv4
  da scrivere nelle configurazioni dei dispositivi; vuoto = IPv4
  dell’uplink), `dns` (IPv4 per i dispositivi con `exit`, predefinito 1.1.1.1);
- `add_peer`: `name` (1–32 caratteri, unico senza distinzione di maiuscole),
  `lan` (predefinito true), `exit` (false), `pq` (false), `public_key`
  facoltativa. Senza chiave Phoenix genera la coppia e restituisce la chiave
  privata una sola volta nel testo `config` (wg-quick); non la salva;
- `update_peer`: `id` più `name`, `lan`, `exit`, `pq`;
- `remove_peer`: `id` (rimuove anche la chiave Rosenpass del dispositivo).

Ogni dispositivo nello stato: `id, name, public_key, lan, exit, pq, address,
latest_handshake_age_s, connected` (handshake ≤ 180 s), `rx_bytes, tx_bytes,
endpoint` e, se post-quantum, `pq_status{state: waiting|exchanged|stale|stopped,
key_age_s, exchanges, peer_key_fingerprint}`. Nessuna chiave privata né PSK
nelle risposte, salvo la chiave privata generata in `add_peer`.

Codici: `invalid_server_request`, `invalid_server_action`,
`invalid_server_port`, `server_ports_conflict`, `invalid_server_endpoint`,
`server_endpoint_unknown`, `invalid_server_dns`, `invalid_server_key`,
`invalid_peer_name`, `duplicate_peer_name`, `duplicate_server_peer`,
`too_many_server_peers`, `invalid_server_peer`, `server_peer_not_pq`,
`pq_unavailable`, `invalid_pq_public_key`. Nel campo `error` dello stato:
errori di configurazione (`up: false`, nuovo tentativo ogni 10 s) e
`pq_daemon_stopped`; non toccano la VPN di Phoenix.

Post-quantum per dispositivo (`pq: true`, richiede `pq_rosenpass`): stessa
modalità rigorosa del client. Il responder Rosenpass di Phoenix ascolta su
`IP uplink:pq_port` (unità transitoria `phoenix-pq-server.service`) con la
stessa coppia di chiavi del gateway (`GET vpn/pq/public-key`); il dispositivo
esegue Rosenpass come initiator verso quell’indirizzo e il suo file `.pk` va
caricato con `server/pq-key`. Fino al primo scambio il dispositivo ha una PSK
casuale: nessun handshake. Se il responder termina, le chiavi già scambiate
restano valide fino alla loro scadenza (180 s + 10 s), il responder riparte
dopo 10 s e il dispositivo rinnova la chiave al proprio rekey successivo
(circa 2 minuti dopo l’ultimo scambio);
nessun altro canale fornisce chiavi.

Persistenza: `state/server-private.json` (0600: chiave privata del server e
dispositivi). Il server attivo torna all’avvio del worker. Phoenix-to-Phoenix:
l’altro Phoenix importa la `config` come profilo WireGuard (anche con
post-quantum); non c’è instradamento LAN-to-LAN perché tutti i Phoenix usano
le stesse reti 192.168.9.0/24 e 192.168.7.0/24.

Richieste API e tick di supervisione: una richiesta attende fino a 2 s il
lock del tick da 1 s invece di rispondere 409; risponde 409
(`command_in_progress`) solo se un comando VPN è davvero in corso.

Divergenze: ESP32 non ha il server (capability assente, scheda nascosta,
endpoint non implementati). IPv6 non supportato; un solo server per gateway.
