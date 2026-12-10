SOSPESO
Ripristinata la continuità U17.4–R1301.1–TP14.1 e verificati tutti i 15 pad VBUS. Superate 921 verifiche pregresse e quattro controlli USB. Zero nuove chiusure su copia e zero sull’adottato.

La riposa di SYS_3V3_PG da In1 a In3 recupera **1,398408 mm² di riferimento GND** sotto la dorsale VBUS. Restano scoperti 0,019705 mm², tutti nell’antipad della presa R601.1. Il raccordo passa da 10,193860 a 7,814823 mm. Il distacco minimo è 300 µm dal rame estraneo e 450 µm dal foro estraneo. La copertura In4 è completa fuori dai due antipad terminali. Le piste fisse conservano il riferimento e i file di foratura PTH e NPTH coincidono.

Dopo refill e ricarica, la copia conserva **570 isole, 285 aperture su 189 reti e le stesse 122 firme DRC** per tipo, severità, UUID e XY. L’adottato resta a 287 aperture e 121 firme. Le due chiusure TX2 della copia risalgono al lotto U8 già in revisione CAM.

Delle 45 reti dedicate, 22 hanno tutti i pad connessi. Le altre 23 contano 30 aperture USB-C e due add-on. Nessuna delle loro isole interseca la finestra autorizzata, anche considerando tutto il rame connesso. Il rapporto identifica i pad e la causa del blocco per ciascun gruppo.

Il replay in directory nuova ha riprodotto byte per byte il PCB, le misure e i due archivi. L’inverso ha restituito lo SHA-256 integrale del padre. Tempo CAD osservato **7 min 41 s**. Restano da qualificare la portata della dorsale e le tolleranze CAM.

| PCB privato | SHA-256 |
|---|---|
| Padre RX2 | `568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78` |
| Combinato PG su In3 | `7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832` |

[Rapporto e inventario](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/pg-in3/README.md) · [PCB combinato](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/pg-in3/combined/phy-joint.kicad_pcb) · [Delta e firme DRC](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/pg-in3/evidence.zip) · [Replay](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/pg-in3/replay.sh)