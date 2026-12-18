# Attività ordinate

- [x] Ispezione cartella inizialmente vuota, SDK e schema ufficiale.
- [x] Pin SDK e dipendenze, build P4 v1.x e USB laboratorio, test core UBSan.
- [x] Identificazione scheda collegata: P4 v3.1.
- [x] Backup completo verificato e primo boot sulla scheda; pairing persistente verificato.
- [ ] Ethernet: link, DHCP, rinnovo, perdita cavo, IP statico.
- [ ] USB: fixture VBUS approvata elettricamente, enumerazione macOS, DHCP/DNS/NAT.
- [x] Implementazione API/pannello e hash token NVS; prove dispositivo ancora aperte.
- [x] Implementazione firewall/gate e WireGuard IPv4 subset; prove end-to-end aperte.
- [ ] Test leak, avvio/cambio mode/uplink/server, PMTU, frammentazione e reconnect.
- [ ] Estendere parser standard, endpoint DNS, più profili, storage protetto e rotazione disattivata di default.
- [x] C6: trasporto SDIO e scansione provati sul dispositivo; versione slave non identificabile via RPC recente.
- [ ] STA/AP NAT, credenziali e DHCP implementati e compilati; connessione/client ancora da provare.
- [x] Selezione manuale uplink e blocco transizioni implementati; prove traffico ancora aperte.
- [ ] Priorità/failover configurabili.
- [ ] Regole configurabili, profili casa/ufficio/viaggio, eccezioni LAN esplicite; DNS filtering opzionale.
- [ ] API TLS/pinning, rate limits, migrazioni configurazione e reset autenticato.
- [x] OTA firmata software implementata, build e test firma host positivi/negativi.
- [ ] OTA HTTP sul banco, rollback/power interruption e recupero.
- [ ] Soak, RAM/CPU, throughput/latency delle quattro modalità, ottimizzazione.
- Touch: escluso esplicitamente dall'utente; non implementare.
- Post-quantum: ricerca fuori dal percorso operativo, nessun protocollo inventato.

## Ricerca futura per Phoenix G1

- [ ] Valutare [NoModem](https://github.com/jonathanmuller/NoModem) su ESP32-S3
  come accessorio per la **telemetria LTE di emergenza** quando la connessione
  principale cade. Provare in laboratorio autorizzato l'invio di brevi messaggi
  di stato e allarmi. Misurare consegne riuscite, ritardo, riconnessioni e
  consumo per messaggio. L'uso su rete pubblica resta da validare. L'esplorazione
  è indipendente dal routing e dalla distinta base della scheda attuale.
