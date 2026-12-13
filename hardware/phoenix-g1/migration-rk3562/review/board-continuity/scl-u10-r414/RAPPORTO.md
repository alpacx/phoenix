# I2C0_SCL fra U10.A3 e R414.1

Il ramo raggiunge la via esistente a (75,56 31,68) sul gruppo di R414, R416 e U1.AG23. I quattro pad sono continui. Pista da 0,20 mm per 27,383 mm totali, quattro PTH da 0,45/0,20 mm e una quinta via per il ritorno. R1002 si sposta a (59,71 24,38) a 80°, C519 a (59,60 25,94) a 191°. Il ramo di misura di R1001 e C1020 e le piste Wi-Fi restano intatti.

Registro `70a5d47a98c3fb9cadf94b5a25bb3d4905121b95`, manifest `layout-auto-172-5af9cf2a.json` SHA-256 `8475e86202755ebd2b5f50a707b84a8efb66914c279b24cdd4fdb50dac1b2099`. Padre `5af9cf2a72b315397208c8ce28a49d07208170246a6b336b802147479e54a162`. Candidato `e0b3e2c91e4af7e4802f15ce1d3763f2c91a93a5dd69c915b20294147fd89bae`. Dalla root con TMPDIR impostata e il registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-scl-u10-r414.sh

## Continuità e vincoli

KiCad 10.0.7, refill, ricarica e DRC nativo. **171 aperture su 152 reti**. Un solo accorpamento su 2.008 pad, da 457 a 456 gruppi. Nove prove di taglio indipendenti ripristinano tutti i gruppi del padre. Passano 1.038 coppie pregresse, quella nuova, 634 controlli locali e quattro aggiuntivi del selettore USB. Le 121 firme via_dangling restano identiche per UUID, posizione, tipo e gravità anche sul combinato. Invariati progetto, librerie, regole e impostazioni.

- Su In2 +5V_MAIN si divide fra (58,89 26,04) e (62 23). Prima era largo 0,80 mm. A ovest resta a 0,80 per 2,722 mm e scende a 0,50 per 2,220 mm. A est passa da 0,65 a 0,35 per 2,157 mm e poi a 0,55 mm. Erosioni indipendenti di 249 e 174 µm. La ripartizione delle correnti, la caduta e il riscaldamento vanno verificati sullo stackup reale.
- La via di +3V3_PMU va a (59,237 24,446), quella di SDA a (60,42 24,763), RESET_N a (64,74 19,25). Restano i due lanci da 0,20 mm su passo 0,40 mm del regolatore, con erosione 85 µm su A2 e A3. I tratti nuovi di SDA conservano 99 µm. SCL passa su F fra i pin MDI di J2. Nessuna modifica alle coppie, verificare accoppiamento, carico del bus e tempi di salita.
- Margini geometrici residui su sei Gerber ed Excellon in µm oltre i limiti applicabili. Pista–rame 6,240, pista–foro 7,559, land–rame 8,107, land–foro 7,717, anello–rame 0,500 sul piano di RESET_N, foro–foro 209,155 e foro–rame 0,499 sui piani riempiti. Minimo radiale 125 e distanza minima tra courtyard 25,147. Resta la verifica CAM e di montaggio.

## Ritorni

I due piani restano ciascuno in un poligono di massa. Su ciascuno persi 2,059 e recuperati 0,488 mm². Nessuna scopertura fuori dagli antipad propri su tratti e land modificati. Due intersezioni da 0,0103 µm² con WIFI_VBAT conservano esattamente la scopertura precedente fuori dagli antipad, 32,927 µm² e 2.625,909 µm².

Le vie comuni salgono da 302 a 303 con il nuovo ritorno in (68,552 20,38). Le quattro transizioni SCL distano 0,683, 2,597, 0,727 e 2,021 mm dalla massa più vicina. La via comune di C519 e U25.20 passa da 0,60/0,30 a 0,45/0,20 mm e migra a (58,59 24,32). Raccordi da 0,20 e 0,30 mm. Quattro distanze di ritorno aumentano, in mm con il prefisso UUID.

| Via | Rete | Prima | Dopo |
| --- | --- | ---: | ---: |
| 07deb19 | WIFI_CLK | 1,862 | 1,909 |
| 15fed31 | I2C0_SDA | 1,719 | 1,883 |
| 3c16912 | ETH_MDC | 2,628 | 2,743 |
| c81192c | WIFI_D1 | 2,350 | 2,470 |

La capacità della via condivisa e i ritorni in frequenza richiedono ancora qualifica. Il candidato non è pronto per produzione.
