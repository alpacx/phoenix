# VDD_LOGIC da L401.2 al banco orientale

Collegati C1614.1, C1610.1, C1611.1 e C1612.1 all’uscita di L401. Il ramo di 20,237100 mm usa 0,80 mm su F.Cu, 12,152479 mm a 0,60 e 5,066293 mm a 0,40 su In3, poi 0,40 mm sul retro. Restano separati il gruppo del SoC con C1609, C1613 e C1615 e il tratto di commutazione PMIC_SW1 a monte dell’induttore.

Padre `layout-auto-178-7c753177.json` in `c4384a27674dec38038230b9d045e4788ae9eb67`. SHA-256 manifest `c20fcd9168f526377463987604f5f2d63cc7fae550d39ed3ad5f4cca8e48e535`. PCB `92558d104950b2975afde41d4a283ec8dd7dcdc3e590fb6024174eda4daed0b1`. Replay isolato dalla root con TMPDIR impostata

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-logic-banco-est.sh

Ricarica nativa KiCad 10.0.7 dopo riempimento. **177 aperture su 156 reti**, una fusione su 2.008 pad, da 463 a 462 gruppi. Le due vie e il tronco sottoposti a tre tagli indipendenti ripristinano la partizione precedente. Superate 1.032 coppie pregresse, quella nuova, 471 controlli locali e i quattro controlli USB. Il confronto delle 121 firme DRC per tipo, gravità, UUID e posizione dà zero aggiunte e zero rimozioni. Progetto, librerie, regole e impostazioni DRC invariati.

## Ritorni e margini residui

- In1 e In4 restano ciascuno un poligono di massa, con 301 vie comuni. I nuovi PTH 450/200 e 600/300 µm distano 0,905 e 1,018 mm dalla massa più vicina. Le aperture dei piani tolgono circa 0,895 mm² per piano. Nessuna nuova perdita fuori dagli antipad locali sotto il rame. Il raccordo U25.29 da 0,30 mm si accorcia di 0,338 mm con la via in (54,895 18,963). Una via WIFI_VBAT, UUID d95dbb5…, passa da 0,984 a 1,126 mm dalla massa comune più vicina. J2001 e l’antenna restano fermi.
- Conservate le larghezze a 1,00 mm per +5V_MAIN e 0,20 mm per EXP_SPI_MOSI. Le lunghezze variano rispettivamente di +0,780096 e −0,403321 mm. Al passaggio già presente su +3V3_SYS in In4 le proiezioni senza GND scendono da 3,916860 a 3,703295 mm² e da 0,477622 a 0,471241 mm². SCL resta invariata.
- Su sei Gerber ed Excellon, eccedenze minime in µm sulle regole applicate. Pista–rame 7,412, pista–foro 8,665, anello–rame 14,944, foro–piazzola 13, foro–foro 366,586. Foro–rame 0,499 sui piani riempiti e 11,988 sugli altri strati. Anello radiale minimo 125. Raggi di erosione conservati in µm 199 e 299 su In3 per VDD_LOGIC, 199 sul retro, 399 sulla faccia, 499 sul 5 V, 99 su MOSI e 149 su GND.

I residui sono geometrici sul progetto nominale. Rimangono da qualificare tolleranze CAM, corrente e caduta di tensione, integrità dei segnali, ritorni RF e comportamento del regolatore. Il PCB ha ancora connessioni aperte e segnalazioni pregresse.
