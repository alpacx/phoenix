# VDDA0V9_PMU fra U1.1M11 e U4.20

Il padre è `422b543b0ebb6fee4880b5a1a39a71a77beca6aa` su hardware. Manifest `layout-auto-146-3ed0bd19.json`, SHA-256 `03fac3b2644bcad942a6deb445bba4c14a4411c1d3c347403d890aa30e5ffc1f`. PCB di partenza `3ed0bd1999417bcafab4996d3fa08a3ad4883c48a2b1b25f3383fc4b1742eb78`.

Candidato `b0f20362e2130fab8d6f011dd09e386ff685fd385e2952eda1111351d01abee4`. Dalla radice del worktree, con TMPDIR impostata e il registro Git del server accessibile, eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-pmu-m11-ldo.sh`. Ricostruzione in un solo stadio dal padre ufficiale usando route.json in µm. Il replay riempie, salva, riapre e confronta scheda e verifiche.

## Rame

Il tratto da 200 µm su In2 usa le vie di C1629 e C462. Dall'uscita a (44,716 · 22,366) passa fra VDDA_0V9 e +3V3_IO, costeggia quest'ultima a est e raggiunge la via a (57,862 · 13,102). Aggiunti 19,0533 mm su In2. Il rame complessivo della rete misura 23,0223 mm. Nessun foro aggiunto. Ripresi gli accessi della via PMU e di +3V3_SYS accanto a U4.

Il collegamento VCCA_1V8 fra (48,032 · 19,880) e (47,970 · 17,953) passa su In3 a est di SOC_EMMC_CLK. Scartata la traversata su In1 per il taglio del piano. Le tre piste EXP vicine hanno un tratto a 120 µm, superiore al minimo 76,2 µm. Sul lato L402 SCL ha anche 1,53 mm circa a 175 µm. Le variazioni aggregate di CLK, CS0 e SCL sono rispettivamente +0,0471, +0,1502 e −0,0346 mm. C422 si sposta verso nord di 40 µm. Conservati 400 µm o più sulle piste cambiate di CPU e GPU. +3V3_IO mantiene almeno 200 µm, con 300 µm nel rettilineo verso il PMIC. Le due vie DDR a (54,800 · 14,200) e (54,920 · 14,745) restano ferme.

## Riscontri e limiti

KiCad 10.0.7 ricarica 2.008 pad immutati per UUID, riferimento, numero e rete. Le 431 isole diventano 430 per l'unica fusione dichiarata. Sette tagli indipendenti ripristinano ciascuno la partizione del padre. Verificate 1.064 coppie precedenti, una nuova e 1.009 controlli di banco e locali. Restano 145 aperture su 132 reti. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e severità, anche col selettore USB e i quattro collegamenti. Per le aperture cambiano 31 marcatori in uscita e 30 in ingresso. Il solo decremento per rete è quello di VDDA0V9_PMU. Dettagli in drc-delta.json. Invariati progetto, regole, librerie e 106 UUID riservati. Distanza dal disco H8105 almeno 19,913 mm.

Le 25 verifiche di erosione in vincoli.json includono i due rami DDR isolati a 465 e 235 µm di raggio, il tronco a 295, +3V3_IO e PMU su In2 a 99 e il contatto su U4.20 a 50. Il pad PMIC è largo 150 µm e il raccordo è sul bordo. Le somme geometriche lunghezza/larghezza su In2, includendo tutte le diramazioni, passano da 165,063 a 163,393 per DDR, 93,866 a 93,812 per CPU, 63,841 a 63,470 per GPU, 599,035 a 599,500 per IO e 11,339 a 12,359 per VDDA_0V9. La distribuzione della corrente richiede una verifica elettrica dedicata.

Margini minimi residui oltre la regola applicabile in µm da Gerber ed Excellon. Pista–rame 0,499548, pista–foro 1,841233, pad–rame 21,579979, pad–foro 123,463890, anello–rame 0,499834, foro–rame 0,499396, foro–pad 2,296554 e foro–foro 5,964911. Anello 125 µm. Distanza fra courtyard C421 e C422 di 20 µm. Valori nominali molto stretti.

I piani GND restano ciascuno un poligono con 316 vie comuni. Fra le 565 vie delle altre reti nessuna distanza dalla massa comune aumenta. Le due transizioni PMU distano 1,376 e 2,180 mm dalla massa più vicina. La via CPU passa da 3,345 a 3,037 mm. In1 perde localmente 0,51082 mm² e recupera 0,55344. In4 perde 0,50403 e recupera 0,53287. Le 19 e 11 intersezioni sono in margini.json, inclusi i residui su RESET_N fino a 137,04 µm². Nessuna perdita sotto USB, segnali DDR o WiFi. Sui tratti modificati PMU, IO, CPU, GPU, VDDA_0V9 ed EXP nessuno scoperto oltre gli antipad propri. Restano scoperti parziali su +3V3_SYS, VCCA_1V8 e +1V1_LPDDR4 fino a 15.566,01, 843,26 e 670,34 µm² per oggetto.

Da qualificare caduta e rumore delle alimentazioni, induttanza dei ritorni, segnale SPI e I²C, termica, maschera e tolleranze CAM. Nessuna misura fisica o idoneità alla produzione.
