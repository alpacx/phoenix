SOSPESO  
J3.26 raggiunge la corona RX su B.Cu e la via EXP_GPIO0 ridotta recupera il riferimento In1. U1.Y25 resta aperto. Verificate 921 coppie pregresse e quattro controlli USB. **Nuove chiusure su copia 0, adottate 0.**

- **Ritorni.** Riducendo la sola PTH GPIO0 da Ø0,600/0,300 a Ø0,500/0,200 mm a centro fisso, l’area GPIO0 senza In1 scende da 452.086,071 a **431.152,665 µm²**, con 14.863,848 µm² di margine sulla soglia. Perdita aggiuntiva sotto le altre piste e il lancio RX pari a zero. [Misure dopo refill e ricarica](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-peripherals/hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth/verification.json)
- **Continuità e DRC.** Il combinato conserva 287 aperture su 189 reti e tutte le 122 firme del coupon d’ingresso, inclusa la `via_dangling` RX. Il delta non interrompe connessioni. Restano collegati i quattro pad GPIO0 e i dieci pad +5V_ADDON ripristinati nei lotti precedenti. [PCB combinato verificato](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-peripherals/hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth/combinato/phy-joint.kicad_pcb)
- **Fabbricazione.** I Gerber confermano 150 µm di anello sui sei strati, 200,499 µm dalla corona ai piani e 538,510 µm dal foro al land estraneo più vicino. L’Excellon cambia utensile solo al centro GPIO0. La conferma delle tolleranze CAM resta aperta. [Misure CAM](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-peripherals/hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth/cam-pth.json)
- **Chiusura del lotto.** Classificate tutte le 41 aperture di sezione o d’interfaccia. La ricerca con curve libere ritrova il lancio J3.26. Per J3.25, U1.Y25/Y26 e U10.B1/A3 l’area disponibile per una PTH nelle finestre esaminate è zero. [Classificazione e cause di blocco](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-peripherals/hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth/README.md)

Il replay finale in directory nuova ha riprodotto byte per byte combinato, rollback e archivio CAM in **46 s**. Tempo CAD trascorso complessivo **0,1192 h**. Le modifiche sono locali al feature. [Script di riproduzione](/home/francesco/.local/state/phoenix-queue/jobs/feature/section-peripherals/hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth/replay.sh)

| PCB | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Coupon d’ingresso e rollback | `63b343afc55f80270e900ab4c100419e4ee8755ba7cdb3b8d93fc25b060f6e07` |
| Combinato privato | `9df59010c07710e1edaa010703f714514bcfa7fc31534a3d3a535f416608433c` |