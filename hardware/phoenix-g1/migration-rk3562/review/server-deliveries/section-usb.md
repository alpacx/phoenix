SOSPESO  
Su copia privata, U8.1–C603.2 e U8.2–C604.2 sono chiusi interamente su B.Cu. Eliminate entrambe le PTH di segnale, ripristinati i ritorni U8.3 e U8.8. Verificate 121 firme DRC, 921 coppie pregresse e quattro controlli USB.

**Saldo del combinato:** 287 → 285 aperture su 189 reti. **Saldo adottato:** 287 aperture, zero chiusure adottate. Restano 30 aperture USB-C e due add-on, tutte classificate. Su RX2_P il bordo di J1.A11 entra nella finestra su F.Cu, mentre U8.4 è su B.Cu e manca una transizione autorizzata. Per le altre reti residue la finestra raggiunge al massimo un’isola. [Inventario e cause per gruppo](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/README.md)

La posa prescritta superava il limite nord del courtyard di C603 di **2,107 µm**. Una traslazione di 0,030 mm dei due condensatori e del gomito N ha riportato la posa entro finestra. I due segnali misurano entrambi 1,977107 mm arrotondati. I ritorni misurano 0,813941 e 0,772010 mm. Il minimo rame–rame è 0,200 mm, il minimo foro–land è 0,391636 mm e la perdita aggiuntiva di riferimento sotto le piste fisse è 0 µm². L’Excellon conferma i due soli colpi PTH rimossi e gli NPTH identici. [Misure CAD e CAM](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/summary.json)

**Due replay hanno riprodotto PCB e archivi byte per byte** dopo refill e reload. Il taglio diagnostico è passato da 285 a 289 aperture. Il combinato ha ripristinato entrambe le reti TX2 e i due collegamenti GND, e il delta inverso ha riprodotto lo SHA-256 del controllo. I quattro test USB sono passati sulla copia con il selettore del progetto. Tempo complessivo osservato **0,257 ore CAD**. Restano aperte la qualifica d’impedenza, la risposta ESD, la verifica d’assieme in Z e le tolleranze CAM. [Replay](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/replay.sh)

| PCB | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Controllo TX2 a 18 record e inverso | `18c89cc409c6cf5d02a89073aeed2dcec816f11092366afbb20e9b23c38d3e27` |
| P · U8.1–C603.2 | `d18b373d672677762da315d1881ed03db7e21e84d9e307e45aa3e4e57439bb5f` |
| N · U8.2–C604.2 | `183fb6f5d84db2ae68901d0bdc9dcc307b8bd18cc5e32c291193d2b598f184f6` |
| Combinato P+N | `459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1` |

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/p/phy-joint.kicad_pcb

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/n/phy-joint.kicad_pcb

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-retro/combined/phy-joint.kicad_pcb