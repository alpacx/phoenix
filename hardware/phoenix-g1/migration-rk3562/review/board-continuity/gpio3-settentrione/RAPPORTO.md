# GPIO3 di espansione da U1 a J3

**EXP_GPIO3 da U1.L2 a J3.30.** Da 131 a 130 aperture su 119 reti. Nessuna modifica di componenti o impronte.

Padre miso-argine del registro origin/hardware `acd22881ce05fc2d4d164d2f644d999d1136542a`, layout-auto-131-63e960e0.json, SHA-256 `4ca26bfc5bcbf1e4f2eaefe068c135e7df51100e3f0a92ae23b9c35df2e46263`, PCB `63e960e0b868d1020658daf16ce57310e3416703036dc27ea6eaed80a289b0b7`. Verificati i 20 file registrati del padre.

Candidato `02bee8167d5442eaa3ee04e2dee3bc03a44554da0dc358d564efda816c26bdc7`. Dalla radice del worktree con TMPDIR impostata eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-gpio3-settentrione.sh

Il replay estrae padre, librerie, regole e strumenti dai riferimenti storici del registro, applica actions.json in µm su copia e ripete riempimento, ricarica, verifiche e confronto degli artefatti con KiCad 10.0.7.

## Percorso e dipendenze

Il lancio da L2 scorre fra il ramo della retroilluminazione e K2, accanto a J1 del processore. Il foro di K2 si sposta verso nord e conserva gli anelli connessi F e In2. Il ramo PWM da 200 µm e le piste VDD_CPU da 400 e 450 µm accompagnano il passaggio, traslando la via di alimentazione a6169965 di 40 µm a ovest e 30 a sud. Su In3 il reset DDR ed EMMC_D0 restano da 200 µm e passano a sud delle transizioni. GPIO3 risale poi sul fronte verso il lato nord, aggira su In2 il foro in (53 · 4) e rientra da ovest fra le due file di J3. Le quattro vie GND già presenti a y 2,05 restano ferme.

| Piano | Arrivo in mm o pad | Lunghezza in mm | Distanza dalla via comune GND in mm |
|---|---|---:|---:|
| F | 35,785 · 16,642 | 2,320690 | 1,778729 |
| In3 | 39,500 · 12,925 | 8,286683 | 0,825379 |
| F | 47,700 · 5,250 | 11,297164 | 0,982344 |
| In2 | 64,300 · 1,865 | 18,819763 | 1,016969 |
| F | J3.30 | 6,076209 | |

Lo sviluppo di GPIO3, esclusi i fori, è di 46,800509 mm. Il lancio usa 2,320690 mm da 80 µm e l'arrivo 0,828174 mm da 180 µm. I restanti 43,651646 mm sono da 200 µm. Quattro PTH di segnale e una cucitura In1–In4 da 0,45/0,20 mm.

Su GPIO0 il lancio frontale passa da 76,2 a 80 µm, su In2 c'è un collo da 125 µm. Su GPIO1 il passaggio fra la nuova via e 8666cf98 impiega 1,234 mm da 80 µm. Il ramo da 500 µm su In2 per C1623.1 raggiunge ora il centro della via 487d86a6. La relativa unione di pista e piazzola della via regge un'erosione da 249 µm contro 238 precedenti. La misura riguarda l'inviluppo esterno del rame, esclusa la sottrazione del foro centrale.

Delta di sviluppo sui rami in mm, escluse le vie. GPIO0 +0,453, GPIO1 +0,235, PWM +0,217, EMMC_D0 +0,278, LPDDR4_RESETN +0,454, VDD_CPU +0,098, VDD_NPU +0,312. Per VDD_NPU il conteggio include ora l'estensione interna alla piazzola della via. Lunghezze e rami MISO, CS1, TX e delle otto MDI invariati.

## Riscontri e margini residui

- In verifica.json i 2.008 pad passano da 416 a 415 gruppi con la sola fusione L2–J3.30. I 28 tagli distinti, sulle quattro nuove vie di segnale e sui segmenti GPIO3 oltre 0,3 mm, ripristinano l'intera partizione di partenza. 1.079 coppie conservate più una nuova, 2.554 verifiche di continuità e quattro coppie aggiuntive sul selettore alternativo USB. In drc-delta.json restano uguali tipo, severità e multinsieme UUID/XY dei 121 via_dangling. Il ricalcolo delle aperture rimuove 33 marcatori e ne aggiunge 32, con il solo calo della rete chiusa. Progetto, librerie, regole e impostazioni DRC invariati.
- Un contorno GND per piano e 329 → 330 vie comuni. In1 e In4 perdono ciascuno 1,445348 mm² e recuperano 0,239293 mm². Analizzate rispettivamente 10 e 2 intersezioni con le perdite. Le 733 proiezioni confrontate, comprese le 656 del padre, coincidono con il selettore USB. Nessuna nuova lacuna fuori dagli antipad propri. Per 958a7905 di +3V3_IO restano 2.177,651446 µm² ereditati oltre gli antipad propri. Le finestre WIFI_D1 di 71.108,882472 µm² e WIFI_VBAT_PG di 46.783,166880 µm² sono geometricamente invariate.
- Nessun aumento sulle 592 distanze di ritorno preesistenti. La cucitura bb71abbf a (35,609 · 14,872) avvicina il ritorno di 4ec7bfb5 da 2,100595 a 0,994807 mm. Il ritorno di a6169965 scende da 1,932382 a 1,911492 mm.
- Minimi oltre regola sugli oggetti nuovi e modificati, in µm, dal rame esportato in margini.json. Pista–rame 2,144996, pista–foro 4,310872, anello–rame 2,144996, foro–rame 0,499396, foro–pad 17,991909, foro–foro 130,831301. Stessi minimi di foratura anche su Excellon. Anello minimo geometrico 125 µm, 25 µm oltre soglia.
- Nessun UUID riservato modificato. Conservati AON, G9, T9, F10 e H8105. Verso il foro in (53 · 4) il margine è di 13,542 µm oltre il raggio di 2,711 mm. Le otto simulazioni degli allargamenti su In3 danno almeno 828,124 µm per +5V_ADDON e 10,365 mm per +5V_MAIN rispetto al rame e ai fori modificati. Ripetuto il controllo degli ingombri di TP11 sulla piastra. Resta la sovrapposizione XY preesistente con C432.
- In tagli.json ci sono 16 prove di alimentazione e delle protezioni MDI, tre confronti sui rami paralleli da 1 V e 111 confronti di partizione su tutti i pad, inclusi gli 86 del padre senza sostituzione di UUID. Provati i tagli distinti e combinati sui due lati di VDD_CPU, su K2, su GPIO1, sul ramo CPU con C1623, sul PWM con K2, su D0 con RESETN e sul ritorno di massa. In vincoli.json 284 prove di erosione, comprese le 250 pregresse e la ricostruzione delle linee GPIO3, MISO, CS1, TX e MDI.

Restano da qualificare la temporizzazione di D0 e del reset DDR, gli accoppiamenti, le correnti e le cadute, i ritorni ad alta frequenza, la meccanica e il CAM, in particolare i colli su GPIO e i margini submicrometrici alla foratura. Nessuna qualifica di produzione.
