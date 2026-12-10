SOSPESO  
U6.16 e U6.17 raggiungono B.Cu in tutte e tre le pose. Passano 921 verifiche pregresse e 4 USB. La perdita di riferimento sotto `CC_OUT1_N` blocca il doppio lancio. **0 nuove chiusure su copia, 0 adottate.**

| Centro N, x × y (mm) | Perdita su ciascuno dei piani In1 e In4 | Foro–land estraneo minimo |
|---|---:|---:|
| 19,481 × 18,625 | 8,549434 µm² | 376,011 µm |
| 19,487 × 18,650 | 8,545730 µm² | 351,519 µm |
| 19,491 × 18,670 | 8,545730 µm² | 331,950 µm |

La soglia di perdita è **0 µm²**. Su 8.194 piste preesistenti, i Gerber isolano il difetto su due tratti di `CC_OUT1_N`, uno su F.Cu e uno su In3.Cu. In tutte le pose la distanza minima corona–rame è 200,500 µm e il nuovo lancio N ha copertura completa fuori dal proprio antipad. [Gerber ed Excellon confrontati](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/tx1-centro-n/artwork.zip)

Dopo refill e reload, ogni posa conserva le 122 firme DRC dell’ingresso e aggiunge la sola `via_dangling` su N. Le 573 isole di pad sono conservate, con **0 connessioni pregresse perse**. Restano 287 aperture su 189 reti. Fra le 32 aperture USB-C e le 2 add-on classificate, la finestra autorizzata raggiunge soltanto l’isola di U6.16. [Classificazione per gruppo e causa](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/tx1-centro-n/README.md)

Due replay indipendenti hanno riprodotto byte per byte i tre PCB di prova. Ogni delta inverso ha restituito lo SHA-256 del combinato P con selettore. Tempo CAD trascorso **0,1622 h**. La consegna è locale su `feature/section-usb`. [Hash e prove di riproduzione](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/tx1-centro-n/summary.json) · [Combinato P verificato](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-usb/hardware/phoenix-g1/migration-rk3562/review/section-usb/c1663/combined-p-only/phy-joint.kicad_pcb)