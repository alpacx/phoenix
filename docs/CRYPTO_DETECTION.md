# Proposta: classificazione della cifratura delle connessioni

Stato: **proposta, non implementata.** Nessun codice, regola nftables o voce API
descritta qui esiste ancora. Le stime di carico sono ipotesi da misurare.

## Obiettivo

Phoenix inoltra il traffico dei dispositivi LAN. Per ogni connessione che lo
attraversa vogliamo mostrare quale protezione crittografica del trasporto è stata
negoziata e in particolare se lo scambio di chiavi è post-quantistico (ibrido
ML-KEM). Lo scopo è dare visibilità al rischio "registra oggi, decifra domani".

Non obiettivi:

- non decifrare il traffico né fare ispezione HTTPS man-in-the-middle;
- non bloccare connessioni in base alla classe (eventuale fase successiva,
  separata e opzionale);
- non giudicare l'affidabilità di un sito o di un certificato.

Il README resta valido ("non è un IDS né uno strumento di ispezione HTTPS"), ma
va aggiornato per citare questa funzione passiva quando verrà implementata.

## Cosa è osservabile senza decifrare

Serve solo l'handshake, cioè i primi pacchetti di ogni flusso.

| Protocollo | Dati in chiaro utili | Esito determinabile |
|---|---|---|
| TLS 1.3 su TCP | ClientHello (gruppi offerti, SNI salvo ECH), ServerHello (cipher suite e gruppo `key_share` scelti) | Gruppo negoziato, quindi PQ sì/no |
| TLS 1.2 | Come sopra più certificato e ServerKeyExchange | Scambio classico, cifrario, versione |
| QUIC v1 (HTTP/3) | Pacchetti Initial cifrati con chiavi derivate dal Destination Connection ID (RFC 9001): contengono ClientHello e ServerHello | Come TLS 1.3 |
| SSH | `SSH_MSG_KEXINIT` di entrambi i lati | Algoritmo KEX negoziato (regola di RFC 4253: primo del client supportato dal server) |
| IKEv2 | Proposte SA in IKE_SA_INIT, scambi aggiuntivi (RFC 9370) | Gruppi e KEM aggiuntivi |
| WireGuard | Messaggi di handshake riconoscibili | Solo "WireGuard": la PSK non è visibile |
| HTTP, DNS/53, Telnet, FTP… | Contenuto in chiaro | Non cifrato |

Codici di riferimento da verificare sul registro IANA prima dell'uso:

- TLS: `X25519MLKEM768` 0x11EC, `SecP256r1MLKEM768` 0x11EB,
  `SecP384r1MLKEM1024` 0x11ED; `X25519Kyber768Draft00` 0x6399 (bozza obsoleta).
- SSH: `mlkem768x25519-sha256`, `sntrup761x25519-sha512` e la variante
  `@openssh.com`.

## Classificazione proposta

| Classe | Criterio |
|---|---|
| `pq_hybrid` | TLS 1.3/QUIC con gruppo ML-KEM ibrido nel ServerHello; SSH con KEX mlkem/sntrup; IKEv2 con ML-KEM aggiuntivo |
| `classical_strong` | TLS 1.3, oppure TLS 1.2 con ECDHE/DHE e AEAD (AES-GCM, ChaCha20-Poly1305); SSH con curve25519/ecdh e cifrari AEAD o ETM |
| `weak` | TLS ≤ 1.1, scambio RSA statico, CBC senza ETM, RC4, 3DES, export; SSH con diffie-hellman-group1/14-sha1 o CBC |
| `plaintext` | Protocolli in chiaro riconosciuti |
| `opaque_tunnel` | WireGuard, OpenVPN, altri tunnel: cifrati ma senza dettaglio |
| `unknown` | Handshake non osservato o non riconosciuto |

Regole:

- conta il valore **negoziato** (ServerHello, KEXINIT di entrambi i lati), non
  quello offerto; gestire HelloRetryRequest;
- la classe descrive solo il trasporto. L'autenticazione resta classica anche in
  `pq_hybrid`: oggi i certificati PQ non sono diffusi;
- il ClientHello che offre ML-KEM supera spesso un segmento TCP (`key_share` di
  circa 1,2 KB), quindi serve il riassemblaggio dei primi segmenti.

## Architettura sul backend Linux

### Cattura limitata ai primi pacchetti

Nel `table inet phoenix` già generato da `firewall.rs` si aggiunge, nella catena
`forward`, una regola di solo log che non cambia il verdetto:

```
# bozza, sintassi da verificare su nftables della ROCK
iifname @lan meta l4proto { tcp, udp } ct original packets <= 8 \
    log group 7 snaplen 2048
```

- NFLOG copia in user space solo i primi pacchetti di ogni flusso, dopo di che
  il kernel smette di inviarli.
- Fail-open: se il worker si ferma, l'inoltro e il firewall non cambiano.
- Va osservato anche il verso di ritorno (ServerHello): una seconda regola sul
  verso `reply` con lo stesso limite.
- L'IPv6 è oggi scartato nella catena `forward`, quindi resta fuori finché non
  verrà supportato.
- Alternativa se NFLOG non fosse adatto: socket `AF_PACKET` con filtro BPF sulle
  porte note. È più semplice da leggere ma copia tutto il traffico filtrato,
  quindi costa di più.

### Worker di analisi

Modulo nuovo `platforms/linux/rust/src/crypto_watch.rs`, eseguito dal worker non
root con le sole capability necessarie a leggere il gruppo NFLOG.

- Socket netlink NFLOG via `libc`, senza nuove dipendenze se possibile.
- Tabella flussi in memoria con chiave 5-tupla e zona conntrack, scadenza dopo
  l'handshake o dopo 10 s.
- Riassemblaggio TCP minimo: primi 16 KB per verso, segmenti in ordine.
- Parser propri e circoscritti per TLS record e handshake (ClientHello,
  ServerHello, HelloRetryRequest), SSH KEXINIT e IKEv2 SA. Sono strutture
  semplici; un parser interno evita una dipendenza nuova, coerente con l'elenco
  corto di `Cargo.toml`. Alternativa: crate `tls-parser` (Rusticata) da valutare
  per licenza e manutenzione in `docs/DEPENDENCIES.md`.
- QUIC Initial: HKDF-SHA256 e AES-128-GCM, più la header protection, già
  disponibili in `ring` 0.17 (modulo `aead::quic`).
- Fuzzing dei parser obbligatorio: leggono dati arbitrari dalla rete.

### Dati conservati

Tabella SQLite (rusqlite è già presente), con conservazione breve e
configurabile:

| Campo | Note |
|---|---|
| `ts_first`, `ts_last` | Inizio e ultima osservazione |
| `client_ip`, `client_mac` | Dispositivo LAN |
| `server_ip`, `server_port`, `l4` | Destinazione |
| `protocol` | tls12, tls13, quic, ssh, ikev2, wireguard, plaintext, unknown |
| `version`, `cipher`, `kex_group` | Valori negoziati |
| `class` | Una delle classi sopra |
| `sni` | Opzionale, disattivabile, non salvato con ECH |

Aggregati per dispositivo e per classe in una tabella separata, così il dettaglio
per connessione si può tenere per poche ore senza perdere le statistiche.

### API e pannello

- `GET /api/crypto/summary`: conteggi per classe, globali e per dispositivo.
- `GET /api/crypto/flows?class=&device=&limit=`: ultime connessioni.
- `POST /api/crypto/settings`: attivazione, conservazione, SNI sì/no.
- Pannello in `shared/web/`: riepilogo per classe, elenco dispositivi con
  percentuale `pq_hybrid`/`weak`/`plaintext`, dettaglio connessioni.
- Funzione **disattivata di default** e attivata esplicitamente
  dall'amministratore.

## Privacy

SNI, destinazioni e orari sono metadati personali degli utenti della LAN.

- Dati solo in locale, mai inviati all'esterno.
- Conservazione breve di default, per esempio 24 h per il dettaglio e 30 giorni
  per gli aggregati.
- Avviso nel pannello quando la funzione è attiva; in contesti aziendali serve
  informativa GDPR.
- Esportazione e cancellazione dal pannello.

## Prestazioni (stime da misurare)

Si analizzano al massimo 8 pacchetti per flusso per verso. Con qualche centinaio
di nuove connessioni al secondo il carico atteso sull'RK3562 è basso, ma va
misurato con la suite in `benchmarks/linux/`:

- throughput di inoltro con funzione attiva e disattiva;
- CPU del worker con 100, 1.000 e 5.000 nuove connessioni al secondo;
- pacchetti NFLOG persi (contatore del socket).

## ESP32

Non prevista nella prima versione. Al più un sottoinsieme (TLS su TCP 443, senza
QUIC né riassemblaggio esteso) dopo aver misurato memoria e CPU disponibili.
Nessuna modifica a SDK o `managed_components`.

## Piano a fasi

| Fase | Contenuto | Criterio di verifica |
|---|---|---|
| 0 | Parser TLS/SSH/QUIC come libreria pura, con test su catture pcap di riferimento (client con e senza ML-KEM, TLS 1.2, SSH OpenSSH ≥ 9.9) | Classe corretta su tutte le catture; fuzzing senza crash per un tempo definito |
| 1 | Regole NFLOG generate da `firewall.rs`, worker e tabella in memoria, nessuna persistenza | Test Docker esistenti invariati; flussi di prova classificati correttamente |
| 2 | Persistenza SQLite, conservazione, API | Test API; cancellazione verificata |
| 3 | Pannello in `shared/web/` | Revisione UI, funzione disattivata di default |
| 4 | Misure sulla ROCK | Report con valori misurati, separati dalle stime |

## Questioni aperte

1. Sintassi e disponibilità di `ct original packets` e NFLOG sul kernel della ROCK.
2. Parser interno oppure `tls-parser`: decisione da registrare in
   `docs/DEPENDENCIES.md`.
3. Classificazione di WireGuard ed eventuale Rosenpass sui tunnel gestiti da
   Phoenix stesso: lo stato è noto localmente, non serve osservarlo dal traffico.
4. Trattamento dei flussi QUIC con versioni diverse da v1 (sempre `unknown`?).
5. Eventuale fase di policy (avviso o blocco di `weak`/`plaintext`) separata da
   questa proposta.
