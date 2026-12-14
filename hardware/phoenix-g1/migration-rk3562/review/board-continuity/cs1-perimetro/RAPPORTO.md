# CS1 di espansione da U1 a J3

**EXP_SPI_CS1_N da U1.AF15 a J3.35.** La via di R2104.1 riceve il segnale da sud sul retro. Il ramo del pull-up resta lungo 0,466690 mm sul fronte. Da 133 a 132 aperture su 121 reti.

Padre uart-tx-varco del registro origin/hardware `cc95836bcbd0d846a824b5ba1189d4baf503483f`, layout-auto-133-75097682.json con SHA-256 `dd0d60e45344a694dcd0ba8d2da02dc3a482eec85c41adbab39c3aa477848405` e PCB `7509768221fb9f0860b9ae5828c53cf2029997ded0fc807391e280f3c374d849`. Verificati i 20 file dello stadio sul registro.

Candidato `8e8c6a1626b5a853454e174a188b33077f7f1899658c839af795c66b7771f169`. Dalla radice del worktree, con TMPDIR impostata, eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cs1-perimetro.sh

Il replay estrae padre, librerie, regole e strumenti dai riferimenti storici del registro. Applica su copia actions.json in µm, riempie, ricarica e ricostruisce geometria, controlli nativi ed esportazioni con KiCad 10.0.7. Nessun componente riposizionato.

## Percorso elettrico

Il lancio passa fra AG14 e AG15. Il clock si apre verso est e il ritorno di AG15 scende sulla via 7f5ccf14. Un ponte su In2 fra SCL e PMIC_INT_N attraversa il raccordo R1506.2 e il lato sud del convertitore Wi-Fi. Il passaggio sale sul fronte a ovest della massa di R2203, segue il bordo sotto PHY_CFG_LDO1 e raggiunge R2104 da sud sul retro. Restano le due transizioni e le piste già presenti fra R2104 e J3.

| Piano | Arrivo in mm o pad | Lunghezza in mm | Distanza dal ritorno comune in mm |
|---|---|---:|---:|
| F | 43,243 · 33,630 | 8,553808 | 1,132285 |
| In2 | 50,911 · 38,046 | 9,086936 | 0,651842 |
| F | 71,060 · 39,350 | 21,216089 | 0,940281 |
| B | 84,900 · 7,445 | 37,979996 | 0,807233 |
| In2 | 70,550 · 0,495 | 17,228784 | 1,569323 |
| F | J3.35 | 0,425711 | |
| F | R2104.1 dalla quarta via | 0,466690 | |

Sviluppo dei segmenti effettivi esclusi i fori e i tratti interni ai pad oltre gli estremi. 94,491323 mm da U1 a J3 e 94,958014 mm incluso il pull-up. 4,769663 mm da 80 µm e 3,784144 mm da 180 µm presso il processore, 86,404206 mm da 200 µm sul resto della rete. Tre nuove vie di segnale PTH da 0,45/0,20 mm. La cucitura In1–In4 f67415c7, stessa foratura, a (85,620 · 7,080) porta la distanza di riferimento di 3e61c56a da 3,59764 a 0,80723 mm e quella di +3V3_PMU f2033507 da 5,17397 a 0,91586 mm.

Sul clock il collo sale da 76,2 a 80 µm, su EXP_I2C_SCL resta a 76,2 µm, limite delle piste EXP. Tutte le altre piste modificate da 200 µm. Delta di sviluppo in mm, escluse le vie, CLK −0,158, CS0 +0,084, SCL −0,294, PMIC_INT_N −0,124, PHY_TXD1 −0,104, PHY_CFG_LDO1 −0,093 e massa +0,090. Su 1e7042c6, fc677e6e, a6c339cd e ceec5abc si mantengono gli anelli sugli strati connessi. Il riempimento, il Gerber e la partizione nativa sono verificati dopo la ricarica.

## Evidenza e margini residui

- In verifica.json la sola fusione tra i 2.008 pad è U1.AF15 con il gruppo di J3.35 e R2104.1. Da 418 a 417 gruppi. Gli otto tagli singoli sulle tre nuove vie e le nuove tratte ripristinano l'intera partizione di partenza. 1.077 coppie precedenti, una nuova, 2.529 controlli totali e quattro coppie sul selettore alternativo USB. Invariati i conteggi delle aperture sulle altre reti. In drc-delta.json restano uguali tipo, severità e multinsieme UUID/XY dei 121 via_dangling. Il ricalcolo delle aperture rimuove 27 marcatori e ne aggiunge 26. Progetto, librerie e regole invariati.
- In tagli.json 16 prove di alimentazione e delle protezioni MDI, tre confronti sui rami paralleli da 1 V e 48 confronti di partizione col padre. Questi ultimi comprendono 26 prove preesistenti e 22 sui rami, sulle vie modificate e sui doppi tagli presso AG15, R2203, SCL e PMIC_INT_N. In vincoli.json 208 prove di erosione e ricostruzione delle otto linee MDI, di UART TX e CS1. Il percorso di massa AG15 tiene 95 µm di erosione fino al centro della via comune.
- Un solo contorno di massa per piano e 326 → 327 vie comuni. In1 con 1,893183 mm² persi e 1,283597 recuperati, In4 con 1,924376 e 1,299933. Analizzate 13 e 3 intersezioni con le perdite. Tutte le piste modificate hanno proiezione coperta oltre gli antipad propri. Per 958a7905 di +3V3_IO la differenza grezza di 0,052056 µm² ricade interamente nell'antipad della propria via 9db49d32. Dopo la sua sottrazione la lacuna residua di 28.120,930899 µm² è identica geometricamente nei due sensi. Tolti tutti gli antipad propri restano 2.177,651446 µm² ereditati. Invariata la finestra WIFI_D1 di 71.108,882472 µm². Le 553 proiezioni confrontate, comprese CS1, TX e le otto MDI, coincidono su scheda e selettore USB.
- Quattro distanze di ritorno aumentano, tutte entro 2 mm. In mm, CLK 1,159 → 1,316, SCL 1,814 → 1,925 e 1,584 → 1,775, WIFI_REG_ON 1,000 → 1,555. Il ritorno di +3V3_IO 8f440928 passa da 1,140 a 0,655 mm.
- Margini minimi rispetto alle regole sui nuovi oggetti e su quelli modificati in µm. Pista–rame 1,999570, pista–foro 6,500034, anello–rame 0,499748, foro–rame 0,498998, foro–pad 53, foro–foro 201,842005. I centri CAD e la foratura Excellon danno gli stessi minimi, con anello minimo geometrico di 125 µm. Verifiche in margini.json.
- Nessun UUID riservato modificato. Invariati AON, G9, T9, F10 e H8105 con margine di 1,124734 mm da H8105 sul rame interessato. Verificate le riserve di +5V_ADDON e +5V_MAIN su In3 anche rispetto alla foratura esportata. Con aac87709 simulato a 0,60 mm restano 1,084 mm oltre regola sugli oggetti modificati. Tutti gli allargamenti rimangono simulazioni.

La tratta CS1 è più lunga di CLK e CS0. Da qualificare temporizzazione, accoppiamento, ritorni ad alta frequenza, rumore del convertitore, corrente, compatibilità elettromagnetica e CAM, in particolare per i margini submicrometrici. Nessuna qualifica di produzione.
