# Tentativi locali VREF, VDC e feedback

Le prove partono dal PCB contact con SHA-256 `1afb68a2c683cd364cc7046079fc671257d8911779725a60b1c1ac4c3c24de1b`. Il PCB contact resta il candidato verificato. [Schermo](followup-screen.json)

- **VREF.** Il raccordo da 0,20 mm di U4.46 ha 0 uscite radiali su 321 contatti nominali da almeno 15 µm. Il ramo comune +3V3_SYS blocca tutti i siti. Un ritocco del solo tratto largo non libera il collo.
- **VDC.** La griglia da 25 µm prova 783 centri di via da 0,45 mm davanti a U4.61. Il minimo è sei interferenze oggetto-strato. Escludendo +1V8_SYS e +3V3_SYS dal solo schermo, resta un sito a (59,350; 4,750) mm. Il coupon usa quel sito con un foro da 0,20 mm e una pista da 0,20 mm verso R410.2. Sposta C481 e C425 verso nord e ridisegna i rami sulle facce esterne. Il DRC sul PCB ricaricato conta 16 nuove violazioni, incluse corti fra il GND di C425 e +1V8_SYS, interferenze dei cortili con C435/L405 e due clearance residue sul retro. PMIC_VDC migliora di un'unione e +3V3_SYS ne perde una. Il tratto da (60,48; 4,00) mm a C481.1 ripristinerebbe il raccordo posteriore interrotto nella prova. Restano comunque i corti e gli altri conflitti. [Geometria respinta](probe_vdc_geometry.py) · [DRC della prova](vdc-probe-drc.json)
- **DDR_FB.** La riallocazione congiunta della via di VCCIO_ACODEC e della via di feedback trova 42 e 51 siti singoli su passo da 25 µm. Nessuna coppia arriva a 0,650 mm di separazione, con un massimo di 0,5154 mm. Estendere la ricerca fino a x = 62,0 mm e y = 14,7 mm sul lato codec e fino a y = 14,3 mm sul lato feedback non aggiunge siti rispetto alla fascia iniziale. Il cambio di via richiede una geometria fuori dalla finestra oppure la deviazione di altra rete.
- **SW3.** U4.25 ha 0 uscite radiali ammissibili su 321 contatti da 0,20 mm e su 391 da 0,35 mm. Il ramo +3V3_SYS di U4.24 interferisce ed entrambi i pad vicini bloccano tutti i contatti a 0,35 mm. Il risultato riguarda i percorsi radiali nella finestra campionata.

## Riproduzione

Eseguire lo schermo con il Python incluso in KiCad. Per riprodurre il coupon su macOS, creare una directory sorella di `pwr-1v8a-contact`, copiare lì `fp-lib-table`, `phy-joint.kicad_pro` e `phy-joint.kicad_dru`, poi eseguire `probe_vdc_geometry.py` con il PCB contact come primo argomento e il nuovo `phy-joint.kicad_pcb` come secondo argomento. Eseguire `kicad-cli pcb drc --format json -o drc.json phy-joint.kicad_pcb` dalla directory della copia. Gli UUID del rame del coupon vengono generati da KiCad. Il confronto riguarda la geometria e gli ostacoli.

## Riassetto VREF con C413 e C424

Le tre copie spostano C413 sul fronte, ridisegnano il percorso +3V3_SYS tra U4.45 e C424 e cercano il ritorno di C413 alla via GND esistente. `front-shift` trasla C424 a (68,100; 6,760) mm. Il terminale di massa di C424 cortocircuita EXP_SPI_MOSI. `front-rotation` ruota C424 a (67,360; 5,700) mm e incontra il cortile di J3, EXP_I2C_SCL e la via PMIC_SCL. Entrambe mostrano 287 giunzioni aperte, con 36 e 19 violazioni aggiuntive nel replay, rispettivamente. `back-rotation` sposta C424 sul retro a (66,100; 6,500) mm. Riusa la via +3V3_SYS a (66,100; 8,100) mm, ma entrambi i terminali del condensatore interferiscono con PMIC_SCL e il VREF termina corto rispetto al pad U4.46. Restano 288 giunzioni e 30 nuove violazioni. Le tre geometrie rimangono respinte e non sono passate alla verifica elettrica e USB. [Geometrie](probe_vref_geometry.py) · [DRC](vref-probe-drc.json)

Per riprodurre le copie usare la procedura del coupon VDC e chiamare `probe_vref_geometry.py` con il nome del caso, il PCB contact e la destinazione.

Per VDC è stato esaminato anche un passaggio sotto il corpo di U4 verso la piazzola esposta. Su 1.740 siti per una via passante da 0,45 mm a passo 25 µm, nessuno è libero. I siti migliori, incluso (59,625; 6,825) mm, sono bloccati dalla piazzola esposta GND U4.69. Lo schermo riguarda le facce esterne e i due strati di instradamento interni. [Risultati](followup-screen.json)

## DDR_FB e SW3 con piazzamenti alternativi

Il coupon DDR_FB porta C463 sul fronte a (60,650; 14,200) mm e R432 sul retro a (59,100; 11,020) mm. Destina il sito di via (60,250; 13,325) mm al feedback e avvicina la terminazione di massa. R431 e la presa +1V1_LPDDR4 restano nella posizione precedente. Il PCB ricaricato mostra un’unione DDR_FB in meno e 32 nuove firme DRC. Il bypass C463 e il suo ritorno interferiscono con L1001/VDD_CPU sul fronte e il foro di massa cade in U25 sul retro. Il tentativo si ferma a questi confini. [Geometria DDR_FB](probe_ddr_fb_geometry.py)

Il coupon SW3 ruota L403 di −90° e lo sposta a (57,200; 14,560) mm. C423 passa a (54,950; 17,000) mm. L’uscita U4.25 resta sul fronte e passa da 0,20 a 0,35 mm. L’uscita +3V3_SYS U4.24 conserva le sezioni da 0,127 e 0,50 mm e si sposta verso ovest. Il DRC rileva 30 nuove firme, comprese interferenze presso l’uscita U4.25, un corto alla via +3V3_SYS sotto L403.1 e un problema di cortile tra C423 e J2001. Il riassetto chiude SW3 e apre un’unione +1V1_LPDDR4 perché il coupon lascia separato il nuovo terminale L403.2 dalla distribuzione precedente. [Geometria SW3](probe_sw3_geometry.py) · [DRC nativo dei due coupon](ddr-fb-sw3-probe-drc.json)

Entrambi i coupon sono respinti prima delle verifiche USB e dei ritorni. Per riprodurli seguire la procedura del coupon VDC e chiamare lo script corrispondente con il PCB contact e la destinazione.

## SW1, SW2 e +3V3_PMU

Il coupon SW1 ruota L401 di 180° a (54,150; 11,500) mm. C422 passa a (52,850; 13,700) mm e il ritorno frontale raggiunge la via GND esistente a (52,100; 10,500) mm. Il raccordo U4.12–L401.1 usa 0,20 mm vicino al pin e 0,50 mm nel tratto esterno. Il PCB ricaricato chiude SW1 e lascia aperta un’unione VDD_LOGIC perché L401.2 resta separato dall’uscita precedente. Il DRC aggiunge 20 firme, tra cui corti del ramo SYS con L401.2 e L402, e sovrapposizione dei cortili C422/L402. [Geometria SW1](probe_sw1_geometry.py)

Il coupon SW2 porta L402 a (54,150; 9,150) mm, lo ruota di 180° e sposta C421 a (52,750; 13,900) mm. Il ritorno frontale di C421 raggiunge la stessa via GND. La via SYS passa da (54,000; 9,400) mm a (55,650; 11,000) mm, con nuovi raccordi sul fronte, sul retro e sul tronco SYS preesistente in In4. Nessuna via viene introdotta sul nodo SW. Il PCB ricaricato chiude SW2 e scende a 287 unioni, ma il DRC introduce 21 firme. La via traslata intercetta le piste EXP_SPI_CLK ed EXP_I2C_SCL su In3. La piazzola L402.1 interferisce con VCCA1V8_IMAGE. [Geometria SW2](probe_sw2_geometry.py) · [DRC nativo](sw1-sw2-probe-drc.json)

Sul ramo indipendente +3V3_PMU, lo schermo riposiziona la via di +3V3_SYS di U4.30 per cercare spazio accanto a U4.31. Su griglia da 25 µm risultano validi singolarmente 56 siti PMU e 46 SYS. La massima separazione dei centri è 0,601 mm contro i 0,650 mm richiesti per due vie da 0,45 mm con 0,20 mm di distanza. Nessuna coppia della finestra passa il controllo congiunto. [Schermo](followup-screen.json)

I coupon SW1 e SW2 sono respinti prima delle verifiche complete di resistenza, ritorni e USB. Il checkpoint contact conserva il PCB verificato. Per riprodurre le copie usare la procedura del coupon VDC e invocare lo script corrispondente con il PCB contact e la destinazione.

## +3V3_PMU/SYS con due vie sfalsate

La ricerca estesa a passo 25 µm raggiunge x = 63,900 mm e y = 16,300 mm sul lato PMU, e x = 60,500 mm e y = 15,050 mm sul lato SYS. Inserendo nello schermo anche il tronco SYS in In4, il modello trova zero siti singoli sui 11.557 PMU e 3.145 SYS. Lo schermo rimuove soltanto la via SYS di U4.30 e i raccordi locali F/B. Conserva il tronco esistente e le altre reti. [Risultati](followup-screen.json)

La copia geometrica verifica su KiCad i siti (61,800; 13,150) mm per PMU e (61,225; 13,325) mm per SYS con nuovi rami SYS su F.Cu, B.Cu e In4. Il PCB ricaricato rimane a 288 unioni aperte. Il DRC aggiunge 17 violazioni, fra cui la distanza fra le vie e due corti PMU con il tronco SYS in In4. La copia si ferma prima dei test USB e dei ritorni. [Geometria](probe_pmu_stagger_geometry.py) · [DRC nativo](pmu-stagger-drc.json)

Il percorso senza nuove vie da U4.31 a una transizione esistente del gruppo PMU sulla faccia frontale è stato cercato con il router del progetto. Anche il ramo indipendente U4.26 verso il tronco +1V1_LPDDR4 su In3 si blocca in partenza nel modello. I due esiti sono riproducibili dal repository con il Python di KiCad e le opzioni seguenti, usando le netclass correnti.

```sh
H=hardware/phoenix-g1
SOURCE="$H/migration-rk3562/experiments/phy-power-parallel/runs/pwr-1v8a-contact/phy-joint.kicad_pcb"
"$PY" "$H/tools/route_open_join.py" "$SOURCE" /tmp/pmu-check.kicad_pcb \
  --a U4.31 --b c599e01f-6b78-4d4d-9cc3-f161a181cad6 --layers F \
  --width .2 --clearance .2 --grid .025 --margin 2 --guard .45 --dry
"$PY" "$H/tools/route_open_join.py" "$SOURCE" /tmp/ddr-check.kicad_pcb \
  --a U4.26 --b 80047388-aa26-4b9e-af09-eeeb404b9632 --layers F,In2,In3,B \
  --width .2 --clearance .2 --grid .025 --margin 2 --guard .45 --dry
```

Per riprodurre la copia sfalsata seguire la procedura del coupon VDC e chiamare `probe_pmu_stagger_geometry.py` con il PCB contact e la destinazione.

## Margine U4.44 e passaggio VREF ad altro strato

Spostare l’inizio della pista U4.44 di 2,25 µm verso l’interno porta l’area conservativa a 0,003004 mm², rispetto a 0,002761 mm². Il contatto resta nominalmente positivo con 20 µm di erosione simulata per contorno. Il margine di clearance modellato verso U4.43/U4.45 scende da 0,200857 a 0,200043 mm. Il coupon mantiene il minimo nominale da 0,20 mm e passa DRC differenziale, 918 coppie più quattro USB e il confronto poligonale dei piani GND. Rimane escluso perché perde 0,814 µm di distanza geometrica rispetto a contact. L’erosione è un confronto CAD, senza tolleranza di processo assegnata. [Misure](u4-contact-fine-geometry.json) · [USB](u4-contact-fine-usb.json) · [Replay](probe_u4_contact_fine.py)

Per VREF la ricerca di un passaggio ad altro strato valuta 2.695 siti per una via passante da 0,45 mm a est di U4.46. Il modello esclude i raccordi frontali SYS che andrebbero riscritti, conserva il tronco in In4 e verifica anche In2, In3 e retro. Nessun sito è libero. I siti migliori, incluso (64,125; 7,880) mm, interferiscono con EXP_I2C_SCL in In3 e con il tronco SYS in In4. [Schermo](followup-screen.json)

## C413 lungo il lato di U4 con C424 in posizione

A 90° e 270°, C413 richiede un cortile di 1,010 × 1,910 mm. Nessuna delle 11.466 pose per orientamento, campionate su passo da 25 µm nella fascia x = 64,500–67,400 mm e y = 6,450–8,875 mm, conserva tutti i cortili. Il canale fra U4 e L403 è largo 1,050 mm. Nello stesso canale, C415 e C414 lasciano 1,670 mm in verticale, 0,240 mm meno del necessario. Il varco orizzontale fra C415 e C424 è di 0,010 mm. La verifica si ferma prima dei raccordi elettrici e non riposiziona C424. [Schermo di piazzamento](screen_vref_contiguous.py) · [Misure](vref-contiguous-screen.json)

Come ramo indipendente è stato provato VCCA_1V8 da U4.3 verso R1504.2. Le 321 uscite frontali campionate per una pista da 0,20 mm sono tutte bloccate da PMIC_SDA e +3V3_SYS. Il router su quattro strati esce con `blocked_endpoint` e zero celle di uscita valide. Riprodurre con il Python KiCad usando `tools/route_open_join.py` sul PCB contact e una destinazione temporanea, con `--a U4.3 --b R1504.2 --layers F,In2,In3,B --width .2 --clearance .2 --grid .025 --margin 2 --guard .45 --dry`. Il PCB contact resta invariato.

## C413 lungo U4 con C414 traslato

Le due copie spostano C414 di +0,290 e +0,340 mm in Y, lasciando in posizione tutti gli altri componenti salvo C413. C413 entra nel varco a (64,630; 8,110) mm con il terminale VREF a nord e a (64,640; 8,150) mm con il terminale VREF a sud. Il DRC nativo conferma l'assenza di nuove sovrapposizioni di cortile. Entrambe le copie verificano 918 coppie di layout oltre al ritorno C414.2–U4.40 e ai due terminali di C413. Restano 287 unioni topologiche aperte in ciascuna copia. [Geometrie](probe_vref_two_positions.py) · [Misure e DRC](vref-two-positions-drc.json)

- **VREF a nord.** Il ramo SYS esistente attraversa C413.1. La copia aggiunge 23 violazioni, tra cui quattro corti con SYS. La clearance geometrica della pista U4.44 scende da 0,200857 a 0,170000 mm.
- **VREF a sud.** VREF e ritorno attraversano SYS. La copia aggiunge 21 violazioni, tra cui quattro corti con SYS. La clearance geometrica della pista U4.44 scende a 0,040416 mm.

Il varco di rame fra le due piazzole del C413 ruotato è nominalmente 0,400 mm. Una sola pista SYS da 0,127 mm con 0,20 mm di distanza per lato richiederebbe 0,527 mm. Il rame non può passare fra i terminali senza variare la topologia. Le due copie restano respinte prima della verifica USB e dei piani di ritorno. Il PCB contact conserva il suo hash.

Per riprodurre le copie usare la procedura del coupon VDC e chiamare `probe_vref_two_positions.py` con `ref-north` oppure `ref-south`, il PCB contact e la destinazione.

## +3V3_SYS su In4 per liberare C413

Partendo dal coupon `ref-north`, la nuova copia rimuove il ramo SYS frontale accanto a C413 e riusa il tronco SYS da 0,60 mm in In4. Due vie da 0,45/0,20 mm a (64,150; 8,300) e (65,450; 7,680) mm danno accesso al tronco da U4.45 e da C424. Il ramo verso C424 conserva 0,85 mm. La coppia di vie evita il varco fra i terminali di C413, senza nuove piste strette rispetto alle sezioni corrispondenti.

Sul PCB ricaricato rimangono 287 unioni aperte. Il DRC riporta 147 violazioni contro le 121 firme del checkpoint contact. La via lato U4 cortocircuita EXP_I2C_SCL su In3. La via lato C424 cortocircuita EXP_SPI_MOSI su In3 e +3V3_IO su In2. Il coupon resta respinto prima di USB e ritorni. Per riprodurlo, generare prima `ref-north` con `probe_vref_two_positions.py`, poi passare la copia e la nuova destinazione a `probe_vref_sys_inner.py` e lanciare il DRC nativo. [Geometria](probe_vref_sys_inner.py) · [DRC nativo](vref-sys-inner-drc.json)

Sul ramo indipendente VDDA_0V9, il router fra U4.21 e C1643.1 restituisce `blocked_endpoint` anche omettendo nella sola prova i due tratti locali SYS dell’uscita di U4.22. Riproduzione con `tools/route_open_join.py`, PCB contact e destinazione temporanea, opzioni `--a U4.21 --b C1643.1 --layers F,In2,In3,B --width .2 --clearance .2 --grid .025 --margin 2 --guard .45 --dry --rip dc482a90,cccf024a`. Il PCB contact resta invariato.
