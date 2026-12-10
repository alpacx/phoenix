SOSPESO  
U2.W12–C1647.1 ripristinata e U8001.A4–corona D1 su In3 verificata. La riposa supera entrambe le soglie Gerber. **Zero nuove chiusure sulla copia, zero adottate.**

- **Margini.** La distanza fra D1 e il rail passa da 225,000 a **249,242 µm**. Fra il tratto riposato e LCD_BL_PWM restano **245,045 µm**, contro i 244 µm richiesti. La pista mantiene la larghezza di 0,200 mm e si allunga di 0,009595 mm, entro il limite di 0,010 mm.
- **Taglio e ripristino.** Il taglio ha isolato solo U2.W12 dai 71 pad del banco +1V1_LPDDR4. Dopo refill e reload coincidono tutte le **900 partizioni** e le **122 firme DRC** del padre, inclusa `via_dangling` su D1. Passano le 921 coppie pregresse e i quattro controlli USB.
- **Ritorni e forature.** In1 copre l’intera larghezza del ramo. La perdita aggiuntiva di riferimento su In1/In4 è zero. Gli Excellon PTH e NPTH coincidono. Il margine nominale più stretto resta 0,500 µm fra corona D1 e piano. Le tolleranze CAM restano da qualificare.
- **Blocco di sezione.** Tutte le 19 aperture STORAGE sono classificate. Nessuna presenta entrambe le isole nella finestra autorizzata. Per D1, U1.J26 resta isolato nell’escape del SoC. Il totale globale resta **287 aperture su 189 reti**. [Classificazione per pad e causa](hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12/README.md)

Il replay in directory vuota ha riprodotto byte per byte il PCB e il rapporto. L’inverso ha restituito il padre esatto. Tempo CAD trascorso **0,0847 ore**. La consegna è locale su `feature/section-storage`. [PCB combinato](hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12/combined/phy-joint.kicad_pcb) · [Delta, UUID/XY e misure](hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12/batch.json) · [Replay](hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12/run.sh)

| PCB | SHA-256 |
|---|---|
| Padre privato e inverso | `575cce79ec9650abe58d3c74ec82972a02bb573903cd77063e0edc9b72eb4261` |
| Combinato verificato | `bfd1461c356ebe8ace3a3e5ff9165291035ce2437308e3430e5ac72ee0aaab58` |
| Adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |