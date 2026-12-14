# VCCA1V8_IMAGE da U4.6 a U1 attraverso C468

Padre ufficiale `dc5a63f404d22cfaa3693d419aa22de482730319`, manifest `layout-auto-145-b0f20362.json` con SHA-256 `886e2268faaf7b3e829031c9feaec825c7dc0c9a1f7cb466fc16e9922fe20fa2` e PCB `b0f20362e2130fab8d6f011dd09e386ff685fd385e2952eda1111351d01abee4`.

Candidato `47bf7b7011a68758fa1202ae150ccc2e4ca7589065ec9841ec5db443e444a8f1`. Dalla radice del worktree, con TMPDIR impostata e il registro Git del server accessibile, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-image-c468-in3.sh`. Il replay ricostruisce un solo stadio dal padre ufficiale usando route.json in µm, riempie, salva, riapre e confronta scheda e verifiche.

## Collegamento e dipendenze

U4.6 e C468.1 raggiungono U1.1M7, M8 e N9 attraverso due vie da 450/200 µm a (42,735 · 22,809) e (53,440 · 6,920). Aggiunti 23,29688 mm da 200 µm su In3 e 0,67231 mm da 300 µm su F presso C468. Prolungato il contatto su U4.6 di 8 µm fino a x 56,158 e ripristinato il centro di massa sotto U1.A27. Il corridoio analogico affianca SDA e EMMC_IO_1V8 fra DQS1N_B, D0 e VCCA_1V8. Piste e fori dei segnali DDR fermi.

La via VCCA_1V8 passa da (47,970 · 17,953) a (48,057 · 18,179), SOC_EMMC_CLK da (48,100 · 19,220) a (48,091 · 19,231). Sul retro VDD_LOGIC usa 200 µm per 1,26096 mm fra CLK e VCCA. R8004 scende di 44 µm e ruota da 0° a 4°. VDD_CPU conserva 800 µm spostando C1601 di (−70 · −310), C1625 di (−78 · +193) e TP1 di (+300 · +92) µm. +3V3_IO conserva 200 µm. +3V58_WIFI arriva a 1 mm fino alla via con raccordo interno locale da 600 µm.

Variazioni di lunghezza in mm su PMIC_SDA +0,14017, EMMC_IO_1V8 +0,13099, EMMC_D0 +0,05358, SOC_EMMC_CLK +0,02004, EXP_SPI_CS0 −0,08855, EXP_SPI_CLK −0,10972, EXP_SCL −0,10579 ed EXP_GPIO1 +0,17353. Le piste EXP locali misurano 120 o 127 µm, GPIO1 resta a 200 µm. Minimo DRU per EXP di 76,2 µm. SOC_EMMC_CLK è ancora aperta verso U8001.M6.

## Ritorni

Aggiunta una via GND da 450/200 µm a (48,736 · 15,730) fra E25 e F25. EMMC_D0 passa da (48,003 · 16,294) a (48,005 · 16,243). Le tre vie GND settentrionali e0c43398, 193cc953 e 3ab60e0e passano rispettivamente da (50,020 · 12,750), (50,100 · 13,350) e (50,450 · 13,050) a (49,230 · 12,354), (50,233 · 13,450) e (50,450 · 13,047). Conservate 11ca e 7f13134c.

Le vie GND comuni ai piani salgono da 316 a 317. Nessuna delle 565 distanze precedenti aumenta. La distanza al ritorno più vicino scende da 2,408 a 0,893 mm per EMMC_D0, da 2,039 a 1,386 per DQS1N_B e da 2,596 a 0,740 per DQ13_B. Le due nuove transizioni hanno un ritorno entro 0,8877 e 1,9629 mm rispettivamente.

Rimane un solo poligono di massa per piano. Per piano si perdono 1,005287 mm² lordi e si recuperano 0,249667 mm². Sono coinvolti 15 e 13 oggetti su In1 e In4. Massimo di 9.477,04 µm² sotto il pad EMMC_D5 aperto. Nessuna perdita sotto segnali LPDDR4, WIFI_ANT o USB. Sulle piste variate, esclusi gli antipad propri, copertura completa per VCCA1V8_IMAGE, PMIC_SDA, GPIO, EXP, VDD_CPU e SOC_EMMC_CLK. Massimi scoperti per oggetto in µm² su EMMC_D0 412,8205, EMMC_IO_1V8 31,2431, VDD_LOGIC 25,88, +3V3_IO 40,584 e +3V58_WIFI 1.724,0115 nell'area delle vie già parzialmente scoperta. Dettagli per oggetto in [margini.json](margini.json).

## Verifiche e margini residui

Al ricaricamento 2.008 pad invariati per UUID e rete, da 430 a 429 isole con la sola fusione dichiarata. Ciascuno dei sette tagli indipendenti, due vie e cinque piste, ripristina le isole del padre. Verificate 1.065 coppie pregresse e una nuova, 1.023 controlli inclusi 42 mirati e 14 aggiunti, 2.089 verifiche complessive più quattro USB. Da 145 a 144 aperture su 131 reti. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e gravità. Fra i marcatori di apertura 35 rimossi e 34 aggiunti, saldo nullo su ogni rete eccetto −1 su VCCA1V8_IMAGE. Invariati progetto, regole, librerie e 106 UUID riservati. Margine rispetto al disco H8105 di 21,95187 mm.

Le 29 verifiche per erosione comprendono raggi di 99 µm su In3 per la nuova tratta, 50 µm a U4.6, 395 su VDD_CPU, 99 su VDD_LOGIC, EMMC_D0 e SOC_EMMC_CLK, 59 sui tratti EXP stretti e verifiche sui ritorni locali. Si vedano [vincoli.json](vincoli.json), [verifica.json](verifica.json) e [drc-delta.json](drc-delta.json).

| Controllo Gerber ed Excellon | Residuo minimo in µm |
|---|---:|
| Pista verso rame | 0,857686 |
| Pista verso foro | 1,105336 |
| Contatto verso rame | 2,950582 |
| Contatto verso foro | 8,064691 |
| Corone verso rame | 0,499804 |
| Foro verso rame | 0,499396 |
| Foro verso piazzola | 1,942345 |
| Foro verso foro | 7,709515 |
| Corona oltre 100 µm | 25 |
| Courtyard fra TP1 e C1625 | 51,328408 |

Le riserve submicrometriche sono geometriche. Restano da qualificare tolleranze CAM, maschera, integrità dei segnali, temporizzazioni, alimentazioni, dissipazione ed EMC. Il risultato non costituisce un rilascio in produzione.
