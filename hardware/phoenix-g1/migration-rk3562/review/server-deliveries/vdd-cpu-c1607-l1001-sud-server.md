SOSPESO  
VDD_CPU C1607.1–L1001.2 resta aperto. Il DRC ricalcolato sul padre conferma 287 aperture e 121 firme per UUID e posizione. Zero chiusure adottabili o adottate nel lotto.

- La prenotazione su `origin/hardware` e i lock del lotto e della zona concordano su `phoenix-server` e sul padre `e3f1bb037bb9`. Lo SHA-256 del PCB C1612+R1503 coincide con il manifest (`4e8eba02…c225c8e2`).
- Il lock ETH di `codex-root` copre tutti gli strati nel corridoio verso U1. Il registro pubblicato riporta ancora come aperta la richiesta di delega per questa derivazione. Serve il via libera del titolare ETH per il corridoio B.Cu/In3.Cu prenotato.
- KiCad 10.0.7 ha riprodotto le 121 firme DRC sulla copia privata. A parità di conteggio, 35 coppie di estremi delle aperture differiscono dal report salvato. Refill, ritorno C1607.2, continuità pregresse e USB restano da verificare su un candidato.
- Worktree pulito. PCB adottato, registro e lock intatti.