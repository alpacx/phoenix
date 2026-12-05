PRONTO  
Completato lo studio in sola lettura di U5.1/2/4/5, U22.1/2/4/5 e J2.P2/P3/P4/P7. Verificati il checkpoint LCSC, le otto aperture MDI e i limiti del modello. Zero chiusure CAD.

- **MDI0** — Preferito il passaggio sui pad U22.1/2 per il maggiore margine di riflessione su 3313.
- **MDI1** — Preferita una derivazione corta e simmetrica su U22.4/5. Nel modello, due rami da 0,75 mm portano la conversione in modo comune a circa −48 dB. Resta da verificare la fattibilità del percorso tra rame, piani di riferimento e fori passanti.
- **Limiti modellati a 500 MHz** — Su 3313, ramo massimo di 4,25 mm per MDI0 e 2,75 mm per MDI1, con sbilanciamento fino a 0,50 mm. Su 7628, rispettivamente 11,00 e 10,75 mm allo stesso sbilanciamento. I limiti assiali sono stati ricontrollati a passi di 1 MHz.
- **Verifica CAD** — Riletto il DRC archiviato associato allo SHA-256 del PCB. KiCad CLI e pcbnew erano assenti, quindi il DRC nativo resta quello del checkpoint. I risultati sono locali, senza commit o push.

[Rapporto e riproduzione](/home/francesco/.local/state/phoenix-queue/jobs/feature/mdi-clamp-fanout-tol/hardware/phoenix-g1/migration-rk3562/review/mdi-clamp-fanout-tol/README.md) · [Curve Sdd e Scd](/home/francesco/.local/state/phoenix-queue/jobs/feature/mdi-clamp-fanout-tol/hardware/phoenix-g1/migration-rk3562/review/mdi-clamp-fanout-tol/curves.svg) · [Geometria e limiti per stack](/home/francesco/.local/state/phoenix-queue/jobs/feature/mdi-clamp-fanout-tol/hardware/phoenix-g1/migration-rk3562/review/mdi-clamp-fanout-tol/geometry-and-budgets.json)