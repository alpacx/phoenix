SOSPESO  
SECTION-USB — Ripristinata `USB_CC2` fra J1.B5, U9.5 e U6.1. Dopo refill e reload passano 921 coppie pregresse e 4 controlli USB. **Nuove chiusure nette sulla copia: 0. Chiusure adottate: 0.**

- **Prova A/B.** Il taglio ha isolato U6.1, portando le aperture da 287 a 288. La riposa le riporta a **287 su 189 reti** e ripristina tutte le 573 isole di pad e le 123 firme DRC del combinato A, confrontate per tipo, severità, UUID e XY.
- **Rame e foratura.** U9.5–U6.1 corre ora interamente su F.Cu. Il raccordo passa da 2,067767 a **1,819239 mm**, con 0,400 mm minimi dal rame estraneo. L’Excellon conferma la rimozione del solo foro PTH Ø0,200 mm a (14,100; 19,200).
- **Ritorni.** Sul foro eliminato, In1 e In4 recuperano un disco continuo di GND di raggio **0,244115 mm**, oltre i 0,200 mm richiesti. La perdita aggiuntiva sotto le piste fisse è 0 µm². Verificati i ritorni separati U7.8/U7.3 e le due uscite TX1 da 1,200 mm.
- **Causa della sospensione.** Delle 32 aperture USB-C e due add-on, nella finestra autorizzata arriva soltanto l’isola di C604.1 su `MUX_TX2_N`. U6.20 è esterno. Nessun gruppo aperto presenta due isole raccordabili nel perimetro. [Classificazione completa ed evidenze CAD](hardware/phoenix-g1/migration-rk3562/review/section-usb/cc2-giunzione/README.md)
- **Riproduzione.** Due estrazioni indipendenti hanno generato PCB, misure e artwork identici. L’inverso riproduce A byte per byte. Tempo CAD trascorso **0,0672 h**. La consegna è locale su `feature/section-usb`. [Replay](hardware/phoenix-g1/migration-rk3562/review/section-usb/cc2-giunzione/replay.sh) · [PCB combinato B](hardware/phoenix-g1/migration-rk3562/review/section-usb/cc2-giunzione/combined/phy-joint.kicad_pcb)

| PCB | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Combinato A e inverso | `a574571a9f8908a2d7f0d98259575d312715b65df2b39ffc39cdccbfb5351a6d` |
| Combinato privato B | `926145936646a8ee19321f922ecf35740e6cbf5568b07b78d2e5fe7fa40c2fd2` |