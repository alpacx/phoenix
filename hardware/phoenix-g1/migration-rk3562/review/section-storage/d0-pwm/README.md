# SECTION-STORAGE · riposa della PTH di EMMC_D0

**SOSPESO.** Sul PCB privato il ramo di U8001.A3 verso R8001.2 conserva la continuità con **8,540 mm di pista in meno** fino al giunto In2. Il PWM di R1801.1 raggiunge U1.L1. Restano aperti U1.J25 e gli altri 18 collegamenti STORAGE. Saldo di sezione **0 nuove chiusure su copia, 0 adottate**. Il DRC globale conta 287 aperture su 189 reti. [Combinato D0, PWM, RESET_N, C8001 e USB](combined/phy-joint.kicad_pcb) · [Delta, UUID e XY prima di ogni prova, firme e misure](batch.json)

## Presa in carico

Il controllo del 10 dicembre 2026 ha trovato la nota `ADAPT-1de9b26994167baa` sia nel BACKLOG operativo sia in `origin/hardware@dba2b36bfd814bff70d15a68493e8600b37ab235`. SHA-256 del registro `1539279f3a5a9b2c0e9e9eea0ef2362760458fc4a84929db0e87d83de642a7e8`. La consegna precedente sul branch è `1705d4346bd6c5f161a07c1a5d400141428e636d`. I lock SECTION-STORAGE e zona-sezione-STORAGE confermano phoenix-server, il worktree e il padre Git `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. SHA-256 del manifest C1612 + R1503 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`.

Prima del taglio la coda indicava SECTION-STORAGE come unico esecutore. Erano registrati due worktree, quello operativo e quello del lotto. Le altre sei sezioni risultavano sospese, il Mac fermo, senza editor PCB o DRC concorrenti visibili sul server. Risorse all'avvio circa 3,8 GiB di disco e 9,3 GiB di RAM disponibili. Il padre nella copia privata coincide con il manifest. KiCad CLI e pcbnew sono in versione 10.0.7.

La nota autorizza il passaggio sequenziale STORAGE–PERIPHERALS per il solo UUID del PWM e per il ripristino dello stesso gruppo. La finestra completa x33,70–36,25 / y11,55–17,10 mm comprende le geometrie rimosse e quelle posate, comprese le larghezze e la corona. La riserva FLASH C2/C4 dello stesso server è sospesa e i suoi oggetti sono fissi. Le riserve IO, MEM, PWR, E7 e zona-U1-escape conservano il loro perimetro. I due tratti In2 che il precedente screening teneva fissi sono quelli esplicitamente delegati fino al giunto. Lo screening storico misurava 52,574 µm con il PWM fisso. Qui la prova taglia fisicamente il PWM e, dopo averlo ripristinato, trasferisce la via D0.

## Oggetti e confronto A/B

| Oggetto | UUID | Geometria in mm |
|---|---|---|
| U8001.A3 / R8001.2 | `b1acf1fb-6be2-45bc-909e-c7dd2d2ba85e` / `3ee6cb1d-e60f-41c6-b852-0cadb7eb9cb3` | B.Cu, (35,750 / 12,250) e (44,690 / 12,200) |
| U1.J25 | `9403c275-cc28-4979-a57d-959055d78cba` | F.Cu, (48,500 / 17,500), isolato |
| R1801.1 / U1.L1 | `e2ed7456-8414-4e6c-8478-a5704a5a0ed5` / `06ef288c-697c-4c7b-a1db-fc42a3568891` | (38,490 / 4,000) e (36,500 / 18,500) |
| LCD_BL_PWM | `7aa3cff4-dac5-4612-a6f0-a547e9eb32a9` | F.Cu da (35,100 / 11,700) a (35,200 / 16,400), larghezza 0,200 |
| PTH D0 | `d7baf347-468c-4a15-8a04-e4e06c162af4` | Da (34,200 / 16,600) a (35,500 / 12,750), stesso UUID, Ø0,450/0,200 |
| D0 In2 | `77b081d0-83f8-431d-8176-1eb988f066b3`, `53535aa0-ff55-4a98-9cc7-bad4ee403056` | Dal vecchio foro a (34,800 / 13,400) e al giunto fisso (36,100 / 12,100) |

I sette segmenti B.Cu originali e i due In2 sono registrati singolarmente sotto `cut-d0.delta.remove` nell'evidenza. Ogni caso contiene SHA del PCB sorgente e inventario preventivo delle geometrie per UUID. Il confronto controlla tutti i record di impronte, piste e vie, le regole del progetto, il contorno, lo stack e la configurazione delle zone.

Il primo rientro PWM univa direttamente (34,925 / 13,150) all'estremo a (35,200 / 16,400). La distanza dal vertice comune del rail +1V1_LPDDR4 a (34,750 / 14,325) scendeva a 73,4 µm per 200 richiesti. KiCad può indicare l'uno o l'altro dei due segmenti del rail al vertice. Sul PCB combinato diagnostico il difetto persiste anche dopo la riposa D0.

Il secondo percorso conserva il tratto verticale prescritto fra y12,350 e 13,150 a x34,925. Rientra via (35,150 / 13,375) e (35,150 / 14,050) fino all'estremo fisso. La pista PWM passa da 4,701 a 4,817 mm. Sui cinque tratti esportati la distanza minima dal rail sale a 205,759 µm. Il rame estraneo più vicino è la corona EXP_GPIO0 a (35,800 / 16,200), a 204,119 µm dal tratto finale. Su B.Cu il nuovo D0 parte dal centro A3, passa per (35,750 / 12,500) e raggiunge la PTH. Su In2 un solo segmento arriva al giunto. La somma delle lunghezze d'asse passa da 10,027694 a 1,488144 mm. Il conteggio del padre parte dall'estremità reale della pista, 0,100 mm dentro il land rispetto al centro. La verifica del ramo ricaricato trova due soli estremi, A3 e R8001.2, e nessuna diramazione o moncone. Il PCB D0 conserva 714 vie.

| Prova ricaricata | Aperture / reti | Coppie pregresse | Firme DRC | Gruppi fisici di pad |
|---|---|---:|---:|---:|
| Padre | 287 / 189 | 921 | 121 | 899 |
| Solo taglio PWM | 288 / 190 | 920 | 123 | 900 |
| Primo PWM, anche con D0 riposato | 287 / 189 | 921 | 122 | 899 |
| Secondo PWM | 287 / 189 | 921 | 121 | 899 |
| Taglio D0 dopo il secondo PWM | 288 / 189 | 920 | 122 | 900 |
| Secondo PWM + D0 riposato | 287 / 189 | 921 | 121 | 899 |
| Solo secondo PWM sul combinato precedente | 287 / 189 | 921 + 4 USB | 121 | 900 |
| D0 e secondo PWM sul combinato precedente | 287 / 189 | 921 + 4 USB | 121 | 900 |
| Rollback per delta inverso | 287 / 189 | 921 | 121 | 899 |

Il taglio PWM separa soltanto R1801.1 da U1.L1. Il taglio successivo separa soltanto A3 da R8001.2. Le due ripose ricostituiscono le partizioni complete dei rispettivi padri e superano il confronto delle 121 firme per tipo, severità, UUID e XY. Sul combinato sono continui anche K5–R8003.2, i sette collegamenti del banco VCC a R8007.2, i quattro di C8003.1 verso M4/N4/P3/P5 e gli otto ritorni di C8001.2. Le quattro coppie del selettore USB sono verificate sul progetto omonimo ricaricato.

## Forature e riferimenti

Il confronto degli Excellon metrici rileva il trasferimento di un solo colpo PTH da 0,200 mm con lo stesso utensile. Gli altri colpi PTH e tutti gli NPTH coincidono. Sui sei Gerber X2 la corona misura 0,450 mm. L'anello geometrico nominale è 125 µm. Il minimo foro–land estraneo è **334,017 µm** verso U8001.A2, con 84,017 µm sopra i 250 richiesti. Con uno scostamento radiale ipotetico di 25 µm restano 309,017 µm verso A2 e 100 µm di anello prima delle tolleranze sul diametro e sull'incisione.

| Strato | Corona–rame estraneo più vicino (µm) | Rame |
|---|---:|---|
| F.Cu | 250,000 | LCD_BL_PWM |
| In1.Cu | 200,500 | Piano GND |
| In2.Cu | 205,330 | EXP_GPIO1 |
| In3.Cu | 691,271 | Corona LPDDR4_DQ11_A |
| In4.Cu | 200,500 | Piano GND |
| B.Cu | 209,017 | U8001.A2 |

Il margine minimo corona–rame rispetto ai 200 µm prescritti è **0,500 µm** sui piani. La proiezione della pista PWM su In1 è interamente coperta. I tratti D0 su B e In2 hanno rispettivamente 0,103876 e 0,100285 mm² scoperti entro l'antipad terminale. Fuori da tale apertura la perdita aggiuntiva è zero su In4 e In1. L'intersezione dei piani KiCad con le piste e i pad fissi non rileva perdite. Le misure locali coincidono sui due PCB con e senza selettore.

La finestra contiene tutti gli oggetti di rame modificati esplicitamente. Il refill In1/In4 produce anche piccole variazioni dei contorni Gerber fuori finestra. L'integrazione dei poligoni sulla griglia dell'export misura rispettivamente **0,045192 e 0,055839 µm² persi**, **75,621293 e 75,618889 µm² guadagnati**. Il combinato D0 è quindi verificato per il requisito di riferimento sotto le piste. Per un confronto che richieda anche piani identici fuori finestra, il replay consegna il controllo `pwm-usb`, che conserva entrambi i poligoni interi e la PTH D0 originale. Timing e tolleranze di fabbricazione restano da qualificare.

## Classificazione delle 19 aperture

La ricerca sul padre ha incluso i bounding box di piste, vie e pad su tutti gli strati. In questa finestra raggiunge **al massimo una partizione per rete aperta**. Su GND entra il gruppo principale. I tre pad eMMC isolati restano fuori. L'inventario include i due estremi DRC per ogni unione e le partizioni fisiche. Le prove precedenti restano valide per i perimetri già esaminati. [Prova RESET_N e accesso M6](../reset-in3/README.md) · [Screening dei lanci CMD/CLK e dati](../CMD-CLK.md)

| Rete e pad | Aperte | Causa del blocco |
|---|---:|---|
| D0 A3/R8001.2–J25 | 1 | Ramo eMMC verificato. Il pad J25 a (48,50 / 17,50) ricade nell'escape U1 riservato. |
| D1 A4–J26, D3 B2–K27, D4 B3–K26, D5 B4–K25 | 4 | Per ciascuna rete arriva solo il gruppo lato eMMC. Tutti e quattro i pad U1 sono fuori finestra. |
| D2 A5–H25, D6 B5–H26, D7 B6–H27 | 3 | Entrambe le partizioni sono esterne per ciascuna rete, con lanci SoC nell'escape riservato. |
| CMD M5–R8002.2–M26 | 2 | Tutti i gruppi esterni. M5 contende RESET_N e VCCQ, M26 è nel campo U1. |
| CLK M6–R8004.2 e M25–R8004.1 | 2 | Accesso M6 già provato separatamente. La terminazione e il lancio M25 sono esterni. |
| STRB H5/R8005.1–L26 | 1 | Il ramo eMMC è continuo. L26 e gli attraversamenti EXP_I2C_SCL e +3V58_WIFI sono fuori finestra. |
| VCCQ C6–banco e 1F14–R8001.1 | 2 | Nessun gruppo raggiunge la finestra. C6 dipende dal ritorno E7, 1F14 dal fanout U1/PWR. |
| VDDI C8001.1–C2 | 1 | Entrambi esterni. Il collo B.Cu a C2 lascia 57,1 µm per una pista da 200 µm, la via centrata dà 150 µm contro 200. |
| GND U8001.C4, N2, N5 | 3 | Le tre sfere isolate sono esterne. La prova storica con PTH centrate produce dodici nuove firme DRC. |

## Riproduzione

Dalla radice del repository, con KiCad CLI e Python pcbnew 10.0.7, eseguire il replay in una directory privata vuota. Per un runtime montato esternamente, impostare anche `CAD_MOUNT`, `KICAD_CLI` e `KICAD_PYTHON`. Il replay usa il padre archiviato, ricarica il progetto consegnato, confronta i 32 export normalizzati e l'intero rapporto di lotto.

```sh
export CAD_SCRATCH="$(mktemp -d)"
bash hardware/phoenix-g1/migration-rk3562/review/section-storage/d0-pwm/run.sh
```

| Artefatto | SHA-256 del PCB |
|---|---|
| Padre C1612 + R1503 e rollback inverso | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| D0 e PWM sul padre, prodotto dal replay | `a383ea5794d58b0919b1ec7d6925f6a5ebd5fd239ece23276bff0befaec0b85e` |
| Padre privato con RESET_N, C8001 e USB | `fd0a71f9207c4aec83f1d4b9e5ab0295f40932769d67fed0a6921b36b6db85aa` |
| Solo PWM sul padre privato con USB | `2a307c35cd444e08471d603793a2588b0115c0045665cde5186b816ca16f749d` |
| Combinato consegnato con D0 e PWM | `34d9758d3925d648322ec8fb0e3ad506710d90b7a9f70764ae2083164474e7b2` |

Dal primo taglio alle 18:21:10 UTC all’ultima riapertura di verifica alle 18:31:26 UTC del 10 dicembre 2026 sono trascorse **0,171 ore CAD**. Il primo DRC del combinato è stato disponibile alle 18:23:17 UTC. Due replay completi in directory nuove sono terminati con codice 0. PCB, delta, rapporto e hash degli export normalizzati coincidono. SHA-256 del rapporto `1811b2841cab787bb449789d13c5d3ae356379a7c37d54fcde37f9d978ede454`.

SECTION-MEMORY risulta sospesa nel registro pubblicato. Il replay F3 isolato già consegnato misura 265,389 µm foro–pad verso G3, margine nominale 15,389 µm. Il combinato F3 + U3 e la revisione CAM rimangono nei rispettivi archivi. [Prova MEMORY distinta](../MEMORY-F3-REPLAY.md)
