# GPIO2 da K3 al connettore J3.29

**129 aperture su 118 reti** dopo il collegamento di U1.K3 a J3.29. Il nuovo PCB ha SHA-256 `5b95dc2f02cad89d8f6b55284c91dc35dbc5f6d2f2a05eb882e2b60462b459a3`.

Il padre è gpio3-settentrione, origin/hardware `69533550d11ea77942cdda9f5f773ead96df7531`. Controllati i 20 file, il PCB `02bee8167d5442eaa3ee04e2dee3bc03a44554da0dc358d564efda816c26bdc7` e layout-auto-130-02bee816.json, SHA-256 `9ab5b574cbd582151f70b71153bbe5b4273c57f25b7f94d9c78b6403117c341b`.

Per la riproduzione dalla radice con TMPDIR impostata eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-gpio2-tangenza.sh

Il replay estrae padre, librerie, regole e strumenti dai riferimenti storici del registro, applica actions.json in µm alla copia e ripete riempimento, ricarica e misure con KiCad 10.0.7. Il confronto include il PCB, i risultati numerici e le firme DRC per oggetto.

## Percorso e dipendenze

| Rame | Arrivo in mm o pad | Sviluppo in mm | Via GND comune più vicina in mm |
|---|---|---:|---:|
| F | 37,977 · 17,321 | 1,518801 | 1,171209 |
| In2 | 43,480 · 12,458 | 14,490399 | 1,140302 |
| In3 | 48,490 · 5,560 | 10,462200 | 1,827895 |
| B | 69,670 · 1,885 | 25,390397 | 1,393167 |
| F | J3.29 | 0,864534 | |

Lo sviluppo di GPIO2 è di 52,726331 mm esclusi i quattro PTH da 0,45/0,20 mm. La partenza usa 76,2 µm, su In2 e all'arrivo sono impiegati 15,354933 mm da 80 µm e gli altri 35,852596 mm sono da 200 µm.

- L'uscita da K3 gira a ovest della massa U1.J3. La via comune 2fb9b84a serve il gruppo 1C1–1F1 e C1608.2. Lo spostamento delle transizioni LCD libera su In3 il passaggio a VDD_CPU da 450 µm, EMMC_D0 e LPDDR4_RESETN da 200 µm. Il ramo di C1608 resta da 500 µm. L'aggiunta di una pista da 220 µm verso 1F1 evita di affidare il ritorno alla sola intersezione dell'anello della via con il pad.
- Fra eMMC e DDR, GPIO1 e GPIO2 scorrono insieme su In2. Il ramo da 1,8 V su U2.U12 conserva 200 µm sul fronte e 350 µm su In2. Il tratto di GPIO1 fra y 14,50 e 17,50 mantiene la verifica a 99 µm. I due segnali EXP hanno colli da 80 µm più a nord. Le piazzole dei componenti e le vie DDR restano ferme.
- L'arrivo su J3 coordina SDA, TX, GPIO0, GPIO1, MISO, clock, CS0 e la massa di J3.37. R2101, unico componente spostato, avanza di 258 µm verso est e 147 verso sud. Resta a −90° sul retro. Il suo pad 1 è a 228,489261 µm dall'anello di clock, conservato su tutti i piani. Il raccordo su In2 termina ora al centro della via 792b476e. CS0 ha 26,498204 µm oltre regola nel tratto ripreso su In3.
- Variazioni di sviluppo sul rame in mm, fori esclusi. VDD_CPU −0,048, +1V8_SYS −0,021, +3V3_IO +0,150, D0 +0,214, reset DDR +0,039, LCD CS −1,467, LCD CLK −0,079. GPIO0 −0,085, GPIO1 +0,771, SDA −0,010, clock SPI +0,234, CS0 −0,253, TX −0,370 e MISO −0,340. Le ricostruzioni indipendenti danno 45,336970 mm per TX, 96,707594 per MISO, 94,958014 per CS1 e 46,800509 per GPIO3. Conservate le otto linee MDI.

## Misure e limiti

- In verifica.json la partizione di 2.008 pad passa da 415 a 414 gruppi. Le 1.080 coppie pregresse e la nuova superano 2.595 controlli complessivi, con altre quattro coppie sul selettore alternativo USB. Trenta interruzioni su GPIO2, comprendenti le quattro vie e i segmenti oltre 0,3 mm, ripristinano l'intera partizione di partenza. In drc-delta.json restano uguali tipo, severità e multinsieme UUID/XY dei 121 via_dangling. Il ricalcolo dei marcatori delle aperture ne toglie 34 e ne aggiunge 33. Identici regole, librerie, progetto e impostazioni DRC.
- In margini.json, un solo contorno di massa per piano e 330 → 332 vie comuni. In1 e In4 perdono circa 2,466650 mm² ciascuno e recuperano 1,366649 mm². Esaminate tutte le intersezioni con le perdite dei piani e le 858 proiezioni nelle due varianti USB. Delle 733 precedenti, 44 sono sostituite. Nessuna nuova lacuna fuori dagli antipad propri. Rimangono le finestre pregresse di +3V3_IO su 958a7905, WIFI_D1 e WIFI_VBAT_PG, con confronto geometrico.
- Su 596 distanze verso massa pregresse la sola distanza in aumento è 00edbe7f di SDA, da 0,765342 a 1,000260 mm. È vincolata a 1,001 mm. La cucitura 2576e763 porta il ritorno del clock da 1,729049 a 0,600327 mm e quello di GPIO0 da 1,482959 a 1,481271 mm. La seconda via di clock passa da 2,033806 a 1,641678 mm. Sono distanze fra centri, da qualificare elettricamente.
- In vincoli.json, 351 verifiche di erosione comprendono le 284 del padre, 35 delle quali su serie sostitutive allo stesso raggio. I giunti di M3 e N3 passano rispettivamente da 97 a 98 e 99 µm. **Su U1.J3 il raggio limite scende da 149 a 75 µm**. Il raccordo di questa sfera di massa usa una pista da 200 µm con ingresso decentrato e si allarga a 300 µm verso la via. La misura riguarda l'inviluppo bidimensionale del rame.
- Minimi oltre regola in µm sugli oggetti nuovi e modificati. Pista–rame 1,346663, pista–foro 2,046280, pad–rame 28,489261, pad–foro 28,796062, anello–rame 1,800363, foro–rame e foro–pad 0,289355, foro–foro 150,327271. Su Excellon i tre ultimi valori sono 0,463978, 0,463978 e 150,333241. L'anello minimo geometrico è 125 µm e il minimo con l'arrotondamento è 124,82 µm. Fra cortili di R2101 e R2103 rimangono 1,482 mm.
- La cucitura in (69,100 · 0,47518) ha un margine di **0,18 µm** al bordo e un foro esportato a 375 µm dal bordo, misurati dal contorno del rame e da quello del foro rispettivamente. Nessuna invasione delle riserve AON, G9, T9, F10, H8105 o degli UUID indicati. Oltre il raggio da 2,711 mm per il foro in (53 · 4) il margine è 5,081 µm. Gli otto allargamenti simulati su In3 conservano almeno 7,5 µm per +5V_ADDON e 5,328 mm circa per +5V_MAIN. Per TP11 resta l'accesso già misurato e la sovrapposizione XY preesistente della piastra con C432.
- In tagli.json, 16 prove su alimentazioni e protezioni e tre confronti sul ramo +1V0_PHY. In aggiunta 166 confronti delle partizioni native includono tutte le 111 prove del padre, 20 delle quali riferite ai rami sostitutivi indicati nel file. Ogni prova ripristina gli oggetti prima di passare alla successiva. Le quattro differenze intermedie sono circoscritte alla seconda via per C1603.2 e C1604.2 e alla presa di U1.1E1 e 1F1 sull'anello di 2fb9b84a. In entrambi i casi la prova è ripetuta interrompendo anche il percorso aggiuntivo. Recuperata l'intera partizione prevista in ogni caso.
- Sono verifiche sulla geometria della copia e sui file di fabbricazione esportati. Restano da qualificare tolleranze di incisione e foratura, maschera, bordo, impedenza, timing, correnti, compatibilità dei ritorni e accesso meccanico. Restano 129 aperture e le 121 vie segnalate dal padre. La scheda non è pronta per la produzione.
