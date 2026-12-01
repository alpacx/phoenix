# Riassetto locale RXDV_CRS e accesso RSET

Il checkpoint `layout-eth-cfg-ext.json` è il PCB di riferimento. La ricerca RXDV_CRS sostituisce, in memoria, i due segmenti del ramo posteriore C522 tra (61,300; 31,284) e (64,850; 33,950) mm. Tiene larghezza 1,55 mm, estremi, via esistenti, resistenze estranee, PHY_RXD1 e tasca Wi‑Fi. La ricerca a un gomito produce 34 deviazioni geometricamente libere. La più corta misura 4,599 mm, ha il vertice a (62,250; 31,400) mm e viene provata anche su una finestra di piazzamento estesa. I risultati geometrici precedono la verifica DRC, di alimentazione e dei ritorni richiesta per adottare un PCB.

Nella finestra stretta, ciascuna delle cinque deviazioni provate consente 96 pose individuali per R511 e altrettante per R523. Rimangono nella stessa striscia di montaggio e nessuna coppia evita la sovrapposizione degli ingombri. Nella finestra estesa a sud ed est si trovano 36.960 coppie compatibili, con distanza minima di 5,731 mm tra i centri dei componenti. La ricerca per componenti connesse, su maglia B.Cu da 25 µm, assegna zero coppie alla stessa regione di instradamento. Il modello rimuove persino i land delle due resistenze dai blocchi per la pista e conserva il vincolo Wi‑Fi. Sedici prove esplicite a piazzamento completo su maglia da 50 µm confermano che i campioni non raggiungono un percorso. Non emerge una chiusura senza nuove vie in questa finestra.

RSET è stato esaminato separatamente usando le forme KiCad, con 25.515 segmenti da 0,20 mm che toccano U5.39. Nessuno arriva alle cinque ascisse di prova rispettando 0,20 mm di distanza dagli oggetti estranei fissi. Le alimentazioni +1V0_PHY e +3V3_PHY impediscono l'uscita verso ovest. Verso l'interno del package interferisce il rame GND. Il risultato riguarda i lanci diretti provati.

Il PCB adottato conserva SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. I riassetti sono prove senza un candidato da sottoporre a verifica 917+4, DRC e piani.

## Riproduzione

Dalla radice del progetto, con `$K` impostato al Python di KiCad:

```sh
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
R=hardware/phoenix-g1/migration-rk3562/review/eth-joint-rxdv-rset
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
board="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
out=$(mktemp -d)
"$K" -B "$R/rail.py" "$board" > "$out/rail.json"
"$K" -B "$R/poses.py" "$board" 62250000 31400000 R511 --wide > "$out/r511.json"
"$K" -B "$R/poses.py" "$board" 62250000 31400000 R523 --wide > "$out/r523.json"
"$K" -B "$R/pairs.py" "$board" "$out/r511.json" "$out/r523.json" > "$out/pairs.json"
"$K" -B "$R/topology.py" "$board" "$out/pairs.json"
"$K" -B "$R/rset.py" "$board" 200000
```

Per la finestra stretta, omettere `--wide` e usare le cinque coordinate del gomito in `evidence.json`.
