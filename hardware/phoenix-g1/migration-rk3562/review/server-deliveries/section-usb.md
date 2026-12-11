SOSPESO  
J1.A6–U9.1 chiuso su copia privata. Ripristinati CC1, CC2 e i ritorni U9.3/8. Dopo refill e ricarica sono confermate le 121 firme DRC, le 921 coppie pregresse e i quattro controlli USB. **Una chiusura rispetto al padre, zero adottate.**

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/isolated/phy-joint.kicad_pcb

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/combined/phy-joint.kicad_pcb

| Verifica | Controllo D+/CC2 isolato | Combinato con U9 traslato |
|---|---:|---:|
| +3V3_AON → pista D+ lato U9, calotte incluse | 0,200 mm | **0,300 mm** |
| +3V3_AON → land U9.1 | 0,200 mm | **0,300 mm** |
| CC2 → land U9.6 | 0,200 mm | **0,250 mm** |
| Lunghezza J1.A6–U9.1, esclusi i barilotti | 8,534678 mm | **8,534998 mm** |
| Aperture sull’intera scheda | 286 su 189 reti | 286 su 189 reti |

Le due copie consegnano la stessa chiusura. La traslazione di U9 di 0,100 mm supera entrambe le soglie di 0,290 mm verso il rail. Il taglio diagnostico frontale aveva prodotto sei aperture temporanee. Il combinato ripristina tutte le partizioni del controllo, conserva il ponte J1.A7–B7 e collega entrambe le masse U9 alla PTH GND e ai piani. Forature identiche al controllo e **0 µm² di riferimento aggiuntivo perso** sotto le piste fisse.

Sono state classificate tutte le 45 reti dedicate. **22 sono continue**. Le altre 23 contano 31 aperture USB-C e due add-on. Per ciascuna arriva nella finestra autorizzata al massimo un’isola di rame. Restano da qualificare tolleranze CAM, impedenza della coppia completa e risposta ESD. [Inventario per rete e ostacoli](hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/remaining.json)

| PCB | SHA-256 |
|---|---|
| Padre adottato C1612+R1503 · 287 aperture | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Controllo isolato | `6a8ba0e7563f63756c8c97bcc65e98087e9e7e5a9a52f43b2f5ff31d716828d7` |
| Combinato | `b99245862512c2e25f7e32904253a050ab024dd3ceb3d263148818bb1a0b21d2` |

Il replay in directory nuova ha riprodotto byte per byte entrambi i PCB, gli archivi e le misure. L’inverso della traslazione ha restituito lo SHA del controllo isolato. Tempo CAD osservato **10 min 49 s (0,180 ore)**. Consegna locale su `feature/section-usb`. [Rapporto completo](hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/README.md) · [Delta e firme DRC](hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/evidence.zip) · [Replay](hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/replay.sh)