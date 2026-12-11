SOSPESO  
J1.A6–U9.1 chiuso su copia privata dopo il ripristino di J1.B5–U9.5–U6.1. Superate 921 verifiche pregresse e quattro controlli USB. Una nuova chiusura su copia, zero sull’adottato.

CANDIDATO_PARZIALE hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/combined/phy-joint.kicad_pcb

| Verifica | Esito |
|---|---|
| DRC dopo refill e ricarica | Da 570 a 569 isole e da 285 a 284 aperture su 189 reti. Conservate tutte le 122 firme per tipo, severità, UUID e XY. L’adottato resta a 287 aperture e 121 firme. |
| Continuità e ritorni | Il taglio ha isolato J1.B5 da U9.5 e U6.1. La riposa CC2 ha ripristinato entrambe le connessioni prima della posa D+. Verificati il ponte J1.A7–B7 e i ritorni GND di U9.3/8. |
| Gerber ed Excellon | D+ misura 8,534678 mm. Restano 235 µm fra corona A6 e CC2, 220 µm fra CC2 e corona VBUS_RAW. Il minimo rame–rame è 200 µm, quello foro–land è 377,353 µm. Aggiunti i soli due colpi PTH previsti. NPTH identico. |
| Piani di riferimento | Copertura completa fuori dagli antipad terminali su In1 per D+ e su In4 per CC2. Perdita aggiuntiva sotto le piste fisse pari a 0 µm². |

Delle 45 reti dedicate, **22 hanno tutti i pad connessi**. Le altre 23 contano 29 aperture USB-C e due add-on. Nei percorsi locali esaminati, B6–A6 interseca il ponte D−, A7–U9.2 interseca CC1 e i due lanci TX1 attraversano VBUS_RAW. Il rapporto identifica pad, ostacoli e riserve per ciascun gruppo residuo. Restano da qualificare impedenza della coppia, risposta ESD e tolleranze CAM.

**SHA-256 del padre** `7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832`  
**SHA-256 del candidato** `d074092032288a0becdd1c3b67db321b77ecec3a83c7b59b27cd05cdba8eb07b`

Il replay in directory nuova ha riprodotto byte per byte PCB, misure e archivi. Il delta inverso ha restituito lo SHA del padre. Tempo CAD osservato **8 min 26 s**. La consegna è locale su `feature/section-usb`. [Rapporto e inventario](hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/README.md) · [Delta e firme DRC](hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/evidence.zip) · [Gerber ed Excellon](hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/artwork.zip) · [Replay](hardware/phoenix-g1/migration-rk3562/review/section-usb/a6-u9/replay.sh)