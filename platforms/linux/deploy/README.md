# Installazione sul target — build di ingegneria

Non eseguire sul Mac. Identificare modello, kernel, interfacce e servizi di rete
prima di installare. Unità systemd e `target.example.json` sono in questa
directory e vengono incluse nel bundle. [Immagine ROCK](../boards/rock4c-plus/README.md).

## Requisiti

Binario statico `phoenix` (nessun runtime Python o librerie di sistema), systemd,
iproute2, nftables, wireguard-tools, conntrack, curl (prove di velocità),
ca-certificates (`/etc/ssl/certs/ca-certificates.crt`, radici TLS per DoH e API
NordVPN), openssl (solo installatore, certificato locale), iw, hostapd,
dnsmasq-base e NetworkManager. Firma e verifica Ed25519 sono nel binario.
Il kernel deve supportare WireGuard, nftables e policy routing. Il supporto
[USB Ethernet](USB_ETHERNET.md) è opzionale e disattivato finché non viene
configurato esplicitamente; cablaggio e VBUS richiedono verifica sul target.

Le risorse possedute sono `inet phoenix`, `inet phoenix_stop`, `phwg0`, `phsrv0`,
la rete 10.97.0.0/24, tabelle routing 17700/17710/17720, mark 0x5048, priorità
17689–17693, 17700–17703, 17710–17712, le unità transitorie `phoenix-pq.service`
e `phoenix-pq-server.service` e `/run/phoenix/rosenpass`.
Devono essere riservate a Phoenix. Gateway dedicato: non un host Docker o router
con configurazione preesistente da sovrascrivere. Le transizioni puliscono
conntrack per 192.168.7.0/24 e 192.168.9.0/24.

## Prima installazione

1. Preparare target.json dal template, con modello esatto letto da
   `/proc/device-tree/model` senza NUL e nomi da `ip -j address`.
2. Creare un bundle allowlisted (`tools/linux-bundle.sh`, vedi
   [UPDATES.md](UPDATES.md)) e trasferirlo via SSH insieme a target.json.
3. Usare l'installatore descritto in [UPDATES.md](UPDATES.md). Rifiuta modello
   diverso e installazioni esistenti. Crea utente di servizio, token e certificato
   locale; non avvia servizi e non cambia la rete.
4. Dopo verifica delle assegnazioni: `sudo systemctl daemon-reload`, quindi
   `sudo systemctl enable --now phoenix.service`.

`phoenix.service` è il frontend HTTPS senza privilegi. Richiede
`phoenix-control.service`, worker root con capability ristrette e socket Unix
privato. Solo l'UID phoenix-web può inviare RPC. Il worker valida nuovamente
policy e comandi. Il frontend riceve token e materiale TLS con LoadCredential;
non accede direttamente al vault VPN o alla configurazione persistente.

Il worker ammette AF_PACKET, necessario per hostapd e DHCP; il frontend no.
dnsmasq DHCP-only usa `--no-daemon` sotto il worker: mantiene UID e capability
già imposti da systemd, senza richiedere CAP_SETUID/CAP_SETGID. Non è un
resolver DNS e non gestisce richieste TCP. Processi e arresto sono gestiti
da Phoenix. La modalità è documentata da dnsmasq come debug: non equiparare
questo deployment di ingegneria a una validazione di produzione.

I profili STA sono keyfile senza password, con SSID codificato come byte decimali;
non richiedono `nmcli --offline`. La password resta nel file privato temporaneo
passato con `passwd-file`, eliminato anche in caso di errore.

Dopo ogni avvio il traffico è bloccato, selezione Ethernet. Una VPN lasciata
attiva dall'utente (`resume`) viene ricollegata dal worker al primo ciclo,
restando bloccata fino all'handshake; disconnessa o in uscita diretta, il
pannello deve richiederla di nuovo. Credenziali salvate non autorizzano mai
un fallback diretto. Il vecchio HTTP monoprocesso resta
solo uno strumento locale di sviluppo, non l'unità installata.

## Accesso HTTPS

Dal Mac: `ssh -N -L 8443:127.0.0.1:8443 utente@IP_DELLA_ROCK`.
Aprire **https://127.0.0.1:8443**. Host/Origin devono corrispondere; non usare
una porta locale diversa. Il browser chiede la password: iniziale `phoenix`,
cambio obbligatorio al primo accesso (12–128 caratteri), 3 errori → blocco di
5 minuti. Il token privato /var/lib/phoenix/admin-token resta valido solo come
`Authorization: Bearer` per l'API da loopback; non inviarlo in chat né metterlo
negli argomenti della shell.

L'installatore genera un certificato self-signed specifico per il dispositivo,
con SAN 127.0.0.1/localhost, valido 365 giorni. Trasferire la sola parte pubblica
`/etc/phoenix/admin-cert.pem` via SSH autenticato, verificarne l'impronta e
configurarla come attendibile nel client. Non disabilitare la verifica TLS.
La chiave /etc/phoenix/admin-key.pem resta privata (0600). Prima della scadenza,
rinnovare il certificato mantenendo i SAN, distribuirne la fiducia e riavviare
il frontend. Il health check dell'updater usa il certificato locale come trust
anchor; non accetta certificati arbitrari. Nessuna modifica automatica al
portachiavi del Mac. Per esposizione diretta su LAN/AP serve un deployment
separato con nomi/certificati e regole d'accesso appropriati: non abilitato qui.

## AP e STA opt-in

AP previsto 192.168.9.1/24, USB eventuale 192.168.7.1/24. Esempio target.json:

```json
"access_point": {
  "ssid": "Phoenix-Test",
  "password_file": "/etc/phoenix/ap-password",
  "country": "IT",
  "dns": "103.86.96.100"
},
"station_interface": "nome_radio_verificato"
```

Radio identificata con supporto AP, paese reale e password ASCII 8–63 caratteri
in file 0600 del servizio. Senza station_interface le azioni STA sono disabilitate.
AP richiede interfaccia non gestita da NetworkManager; se assegnata anche a STA,
Phoenix gestisce il passaggio solo dopo avere escluso connessioni altrui.

Su radio condivisa il passaggio a STA spegne l'AP; selezionare Ethernet lo
ripristina. Su radio separata AP resta attivo. Il profilo STA runtime è in
/run/NetworkManager/system-connections, autoconnect disabilitato, IPv6 disabilitato,
password temporanea privata senza segreti in argv; la copia salvata è nel vault.
All'avvio si recupera soltanto un profilo Phoenix rimasto attivo dopo un crash.

Il routing client/tunnel è dedicato. DNS per le API usa DoH autenticato a
1.1.1.1; DoH e TLS api.nordvpn.com sono vincolati all'uplink scelto, con fwmark
quando attiva la tabella dedicata. Nessun uso di resolv.conf, proxy d'ambiente,
redirect o altra interfaccia come fallback. Se bootstrap DNS o API falliscono,
il tunnel rimane bloccato e il gestore riprova rispettando il paese scelto.
Serve orologio corretto per TLS. I normali servizi del sistema operativo
continuano a usare la loro configurazione di rete: Phoenix non cambia la
route principale di SSH, aggiornamenti OS o sincronizzazione oraria.

DHCP distribuisce i DNS IPv4 del profilo (fino a 3; 1.1.1.1 via tunnel se il
profilo non ne ha); dopo un cambio rinnovare i lease client. Profili WireGuard
importati: qualunque configurazione wg/wg-quick con un solo `[Peer]`; endpoint
con nome risolto via DoH sull'uplink scelto; parti IPv6 e PostUp/PostDown
ignorati, mai eseguiti (dettagli in [API_STATUS.md](../API_STATUS.md)).
I processi AP/DHCP sono dedicati; rollback rimuove soltanto risorse proprie.
SIGTERM e ExecStopPost bloccano l'inoltro; la ripartenza ripulisce le route
possedute e rimuove lo stop guard solo dopo aver installato la nuova barriera.

## Fonti tecniche

- [NetworkManager nmcli](https://manpages.debian.org/bookworm/network-manager/nmcli.1.en.html)
- [Credenziali systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec)
- [Cloudflare DoH JSON](https://developers.cloudflare.com/1.1.1.1/encryption/dns-over-https/make-api-requests/dns-json/)

## Post-quantum (Rosenpass)

Facoltativo: solo con un bundle costruito con `--rosenpass`
([UPDATES.md](UPDATES.md)), che installa `/opt/phoenix/bin/rosenpass` (v0.2.3,
statico). Nessun pacchetto di sistema aggiuntivo; servono systemd in esecuzione
e `systemd-run`. API e comportamento: [API_STATUS.md](../API_STATUS.md).

- Chiavi in `/var/lib/phoenix/pq` (0700): `self.sk` (0600, segreta),
  `self.pk`, `peer.pk` (pubbliche, 524160 byte). La coppia del gateway viene
  generata al primo download della chiave pubblica e resta finché non si
  cancella la directory; `forget` rimuove solo `peer.pk`. Includerla nei
  backup solo se cifrati.
- Il worker avvia `phoenix-pq.service` con `systemd-run` (unità transitoria,
  rimossa all'arresto): DynamicUser, nessuna capability, NoNewPrivileges,
  ProtectSystem=strict, solo AF_INET verso l'IP dell'endpoint Rosenpass
  (IPAddressAllow), @system-service, MemoryMax 64M, TasksMax 8. Il daemon
  vede soltanto `/run/phoenix-pq`, bind mount di `/run/phoenix/rosenpass/unit`
  (0711, padre 0700): configurazione, copia della chiave segreta (0604,
  rimossa all'arresto) e file della chiave scambiata (`osk`, 0602 root).
  LoadCredential non viene usato perché fallisce nei container di test.
- Rosenpass usa UDP dall'IP dell'uplink scelto verso l'endpoint configurato;
  la regola di sorgente 17692 lo instrada sull'uplink selezionato. Come client
  il gateway inizia sempre lo scambio; una porta in ascolto esiste solo con il
  server di accesso remoto e dispositivi post-quantum (sezione seguente).
- Se il worker termina, `phoenix-pq.service` si ferma al successivo avvio
  della sessione (systemctl stop + reset-failed) oppure quando la pipe verso
  il worker si chiude; senza il worker WireGuard non ha comunque una PSK
  valida.

## Accesso remoto (server WireGuard)

Facoltativo, spento finché non viene attivato dal pannello (VPN → Accesso
remoto). API e comportamento: [API_STATUS.md](../API_STATUS.md).

- Interfaccia `phsrv0` (10.97.0.1/24), porta UDP predefinita 51820 su tutti gli
  indirizzi; tabella 17720 con 10.97.0.0/24 e regola 17689 (prima delle regole
  LAN→tunnel), regole 17703 (`iif phsrv0` → tabella VPN 17700) e 17712
  (`iif phsrv0` → uplink 17710), fwmark 0x5048 sul socket di `phsrv0` quando
  l'uplink è selezionato esplicitamente. Forwarding in `inet phoenix`:
  antispoof sulla sorgente, verso le LAN per i dispositivi con `lan`, verso
  l'uscita della modalità corrente con NAT per quelli con `exit`.
- Phoenix non aggiunge filtri in ingresso: la porta UDP (e `pq_port` con
  dispositivi post-quantum) deve essere raggiungibile sull'uplink. Da Internet
  serve l'inoltro UDP sul router a monte verso l'IP dell'uplink; in questo caso
  indicare nel pannello il nome o l'IP pubblico come indirizzo per i client.
  Servizi dell'host in ascolto su tutti gli indirizzi (SSH) sono raggiungibili
  dai dispositivi collegati.
- Stato in `/var/lib/phoenix/server-private.json` (0600: chiave privata del
  server e dispositivi); chiavi Rosenpass dei dispositivi in
  `/var/lib/phoenix/pq/server-peer-ID.pk` (pubbliche). La chiave privata dei
  dispositivi generata da Phoenix non viene salvata.
- Responder Rosenpass: `phoenix-pq-server.service` (stessa sandbox di
  `phoenix-pq.service`, senza IPAddressAllow perché i dispositivi arrivano da
  indirizzi qualunque), in ascolto su `IP uplink:pq_port`, regola di sorgente
  17693 con uplink selezionato; vede soltanto `/run/phoenix-pq-server`, bind
  mount di `/run/phoenix/rosenpass/server`. Parte solo se almeno un
  dispositivo post-quantum ha una chiave caricata.
- All'arresto del worker `phsrv0`, le regole e il responder vengono rimossi;
  al riavvio il server salvato torna attivo.
