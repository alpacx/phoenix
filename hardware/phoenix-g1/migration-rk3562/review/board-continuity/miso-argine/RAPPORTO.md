# MISO di espansione da U1 a J3

**EXP_SPI_MISO da U1.AE18 a J3.33.** Una fusione, da 132 a 131 aperture su 120 reti.

Padre cs1-perimetro, origin/hardware `6b2f8812fb295185614be4db1c718ac004e8f59c`, layout-auto-132-8e8c6a16.json, SHA-256 `35057649cae3f2c1f263a736359cbe43f34f01f4ff356a7ee0abe75f5d0e1ca5`, PCB `8e8c6a1626b5a853454e174a188b33077f7f1899658c839af795c66b7771f169`. Verificati i 20 file registrati del padre.

Candidato `63e960e0b868d1020658daf16ce57310e3416703036dc27ea6eaed80a289b0b7`. Dalla radice del worktree, con TMPDIR impostata, eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-miso-argine.sh

Il replay estrae padre, librerie, regole e strumenti dai riferimenti storici del registro, applica actions.json in µm su copia e ripete riempimento, ricarica, verifiche e confronto degli artefatti con KiCad 10.0.7.

## Percorso elettrico

Il lancio esce tra CS0 e MOSI. Le loro vie traslate e la deviazione di DEBUG_RX liberano il passaggio a ovest di TP11. SCL e il rame di potenza di L2201 si spostano ai lati del corridoio. Un ponte GND su In3 scavalca il passaggio su F, che raggiunge il bordo sud fra il convertitore Wi-Fi e il PHY. Il tratto su In2 passa sotto PMIC_INT_N e raggiunge il lato est, poi In3 risale verso J3. La via di ritorno di J3.37, UART TX, GPIO1 e i due rami di R2101 lasciano libero il rientro.

| Piano | Arrivo in mm o pad | Lunghezza in mm | Distanza dalla via comune GND in mm |
|---|---|---:|---:|
| F | 45,245 · 37,938 | 14,246422 | 1,505280 |
| In2 | 74,800 · 38,650 | 29,962688 | 1,217580 |
| In3 | 74,350 · 3,540 | 46,856001 | 1,246154 |
| In2 | 69,890 · 1,939 | 5,138285 | 0,741114 |
| F | J3.33 | 0,843786 | |

Sviluppo dei segmenti 97,047182 mm, esclusi i fori e i tratti interni ai pad oltre gli estremi. 10,249060 mm da 80 µm, 5,673390 da 110 µm, 3,997361 da 160 µm, 0,843786 da 170 µm e 76,283585 da 200 µm. Quattro PTH di segnale e due GND da 0,45/0,20 mm. La prima cucitura a (44,521 · 27,982) serve In1 e In4. La seconda a (44,742 · 33,154) serve anche F e In3. La via CS0 03648d1d conserva gli anelli connessi F e In3.

Delta di sviluppo in mm sui rami interessati, escluse le vie. CS0 −3,217, MOSI +0,472, SCL +0,128, SDA +1,043, DEBUG_RX +0,143, GPIO1 −0,017, UART TX −0,001, ETH_MDC +0,112, PHY_TXD2 +0,131, PMIC_INT_N −0,424, WIFI_VBAT_PG +0,288, +3V3_IO +0,416, +3V58_WIFI +0,255 e GND +1,473. La linea da L2201.2 a C2204.1 conserva il millimetro di larghezza e regge un'erosione di 499 µm da centro pad a centro pad come sul padre. I percorsi di CS1 e delle otto MDI sono invariati.

## Riscontri sulla copia ricaricata

- In verifica.json i 2.008 pad passano da 417 a 416 gruppi con la sola fusione attesa. I 38 tagli distinti, sulle quattro nuove vie di segnale e sui segmenti MISO oltre 0,5 mm, ripristinano l'intera partizione di partenza. 1.078 coppie conservate più una nuova, 2.542 verifiche di continuità e quattro coppie aggiuntive sul selettore alternativo USB. In drc-delta.json restano uguali tipo, severità e multinsieme UUID/XY dei 121 via_dangling. Il ricalcolo delle aperture rimuove 23 marcatori e ne aggiunge 22, con il solo calo della rete chiusa. Progetto, librerie, regole e impostazioni DRC invariati.
- In tagli.json ci sono 16 prove di alimentazione e delle protezioni MDI, tre confronti sui rami paralleli da 1 V e 86 confronti di partizione su tutti i pad, inclusi i 48 del padre, cinque dei quali con nuove serie di oggetti. La pista F aggiuntiva da 300 µm tra R1506.2 e 7947e20b mantiene il collegamento anche interrompendo 82489833 e 3f542a59 insieme. Verificati anche i tagli singoli dei due rami e delle due vie, quelli sulle cuciture e quelli dei rami presso J3. In vincoli.json 250 prove di erosione comprese le sezioni pregresse e la ricostruzione delle linee MISO, CS1, TX e MDI.
- Un contorno GND per piano e 327 → 329 vie comuni. In1 e In4 perdono ciascuno 1,616047 mm² e recuperano 0,257483 mm². Analizzate rispettivamente 8 e 3 intersezioni con le perdite. Le 656 proiezioni confrontate coincidono con il selettore USB. Nessuna nuova lacuna fuori dagli antipad propri. Per 958a7905 di +3V3_IO restano 2.177,651446 µm² ereditati oltre gli antipad propri. Le finestre WIFI_D1 di 71.108,882472 µm² e WIFI_VBAT_PG di 46.783,166880 µm² sono geometricamente invariate.
- Aumentano due distanze di ritorno alla via comune 526226bb. EXP_SPI_CLK 32de36ad da 1,481762 a 1,729049 mm ed EXP_GPIO0 40b10549 da 0,819813 a 1,482959 mm. Limiti di riproduzione 1,730 e 1,483 mm.
- TP11 avanza di 390 µm verso est fino a (45,49 · 28,66) e R2101 di 535 µm fino a (71,41 · 1,795) sul retro, senza rotazioni. Aggiornare le coordinate della dima. Nelle ipotesi dello studio TIM (0,10 mm, 1°) restano invariati punta massima di 0,8 mm, diametro locale disponibile di 1,629114 mm e 2,72 mm alla piastra. Resta la sovrapposizione XY già presente del contorno di C432 con la piastra. La verifica di quota Z è aperta.

## Margini residui

Minimi oltre regola sugli oggetti nuovi e modificati, in µm, calcolati sul rame esportato in margini.json. Pista–rame 1,891774, pista–foro 7,923899, pad–rame 27,166866, pad–foro 97,740073, anello–rame 4,913951, foro–rame 0,499396, foro–pad 34,465941, foro–foro 241,114026. Stessi minimi di foratura anche su Excellon. Anello minimo geometrico 125 µm, 25 µm oltre soglia. Minimo tra courtyard 98,728 µm.

Nessun UUID riservato modificato. Conservati AON, G9, T9, F10 e H8105 con margine di 1,447345 mm da H8105 sul rame interessato. Le simulazioni degli otto allargamenti su In3 in vincoli.json lasciano almeno 11,5 µm per +5V_ADDON e 101,313 µm per +5V_MAIN rispetto al rame nuovo e ai fori. Per 911b0f10 a 2 mm tra x 22 e 43 si esclude solo il tratto terminale di 180 µm già contenuto nell'anello invariato 82489833. Il test assicura che il nuovo rame non peggiori il vincolo esistente in quel punto. La fattibilità sull'intera dorsale richiede una verifica propria.

La tratta MISO è lunga e presenta restringimenti. Restano da qualificare temporizzazione SPI, accoppiamento, integrità di segnale e alimentazione, correnti, ritorni ad alta frequenza, accesso reale della dima, CAM e tolleranze di produzione, in particolare per il margine foro–rame submicrometrico. Nessuna qualifica di produzione.
