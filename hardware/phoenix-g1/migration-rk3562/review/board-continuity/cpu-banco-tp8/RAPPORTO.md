# C1605 e C1607 raggiungono il gruppo CPU del SoC

Da C1607.1 a TP8.1 corrono 10,191781 mm a 0,30 mm su B.Cu. Il banco passa a 15 pad. Il gruppo di sette pad attorno a L1001 resta separato. TP8 e i due condensatori del banco restano al loro posto. C1617 passa a ovest della pista GPU, C454 occupa la sede liberata e C1683 si sposta verso ovest. Restano da qualificare la distribuzione della corrente e le lunghezze fino al carico.

Padre ufficiale `layout-auto-177-92558d10.json` in `8ed85fdfb19d223ed7d4da116b6a90827a84ac61`, SHA-256 manifest `8c1d72e239e9bc052570813a506def7051099f2cc097670be56868470d204faf`. Intermedio `logic-soc-l401` con PCB `40e99c978da829dc8d190ded4815a0b1141cb931be35e3f398acabdff9125c22`. PCB finale `ff26d4a06833d490e5d0914cc4bf79c9249452bebe60003ee2c8ee0330964e63`. Replay isolati dalla root con TMPDIR impostata, nell’ordine

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-logic-soc-l401.sh
    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cpu-banco-tp8.sh

KiCad 10.0.7, refill e ricarica. **175 aperture su 155 reti**. Sui 2.008 pad si passa da 462 a 461 e poi 460 gruppi. Tre tagli indipendenti ripristinano l’intermedio. Verificate 1.033 coppie pregresse e due nuove, 524 controlli locali e i quattro controlli aggiuntivi USB. Identiche le 121 firme via_dangling per UUID, posizione, tipo e gravità sia sul padre sia sull’intermedio. Regole, impostazioni, librerie e progetto invariati.

## Misure rispetto allo stadio intermedio

- Resta un poligono di massa per piano e restano 302 vie comuni. Il rame spostato rimane sopra la massa eccetto gli antipad propri. Per ciascun piano 0,223 mm² di area persa e 0,407 recuperata. Due distanze dalla massa comune più vicina crescono. Sulla via +3V3_IO da 0,918 a 0,928 mm e su +1V1_LPDDR4 da 1,641 a 1,967 mm.
- +3V3_IO resta a 0,80 mm fra In3, la via e C1683, con 0,122 mm aggiuntivi. C1617 conserva 0,80 mm verso GPU e 0,50 per il ritorno. Il ramo GPU si accorcia di 1,450 mm. Lato C454 il percorso VDD_NPU cresce di 0,570 mm e VDD_NPU_COM si accorcia di 0,536 mm. R424 resta fermo.
- Su sei Gerber ed Excellon i minimi oltre le regole sono in µm. Pista–rame 8,047, pista–foro 22, land–rame 10,546, land spostato–foro 27,181, anello–rame 8,862, foro spostato–land 17, foro–foro 428,464. Foro–rame 0,499 sui piani riempiti, anello radiale minimo 125. Distanza minima fra courtyard 97. La distanza da XTAL24_DRIVE è almeno 274 µm per i fori spostati e 218 per il solo anello spostato su F. L’erosione conserva 149 µm sul ponte CPU e 399 sui due lati della via da 3,3 V.

Le misure sono geometriche. Da verificare in particolare tolleranze CAM, ritorni ad alta frequenza, rumore del quarzo, regolazione e transitori. Non equivale a una qualifica per il montaggio.
