# SECTION-STORAGE · Trasferimento RESET_N su In2 e accesso a M6

**SOSPESO.** La connessione U8001.K5–R8003.2 è ripristinata sul combinato finale. Il ramo EMMC_3V3 su In2 attraversa la finestra disponibile e impedisce la riposa conforme. U8001.M6–R8004.2 resta aperta. Saldo STORAGE in copia **0 chiusure**, saldo adottato **0**. Il PCB finale conserva le 19 aperture STORAGE e le 287 globali su 189 reti.

## Presa in carico e perimetro

Il 10 dicembre 2026 la riga SECTION-STORAGE del registro operativo e quella in `origin/hardware` coincidono al commit `098fac8645e80b2e5e20cf4fd04a633ee5c15855`. SHA-256 del BACKLOG operativo `c32116c835257376cadacae919c6e7cbeb14f056942d4e5966501e199a75a23e`. La nota ADAPT-99e729dede4adf93 individua i due segmenti mobili. La consegna precedente `7bef5571` misurava la collisione con il reset fisso sul sito della PTH di M6. Questo lotto ha tagliato e riposato il tronco in CAD.

Prima del taglio i lock SECTION-STORAGE e zona-sezione-STORAGE assegnavano entrambi a phoenix-server questo worktree e il padre `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. La coda indicava questo solo esecutore, i worktree registrati erano il checkout operativo e quello STORAGE, nessun editor PCB o processo DRC locale era attivo. Gli altri sei lotti di sezione erano sospesi. La delega copriva l'intera finestra x36,4–47,2 / y5,6–8,2 mm per i due UUID RESET_N. L'intersezione con la prenotazione C2/C4 dello stesso server è stata usata in sequenza, conservando tutti gli oggetti VDDI e GND. Il subentro UART/IO della sezione PERIPHERALS e l'escape U1 di codex-root hanno conservato il loro perimetro. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. L'archivio Git ha fornito PCB, regole, librerie e selettore per le copie private. KiCad CLI/pcbnew 10.0.7 ARM64, 4,3 GiB disponibili all'avvio.

## Geometria prima del taglio

| Oggetto | UUID | Geometria in mm |
|---|---|---|
| RESET_N, In3.Cu | `84b1f29e-bcea-4b60-9b77-8e69903c2176` | (36,500 / 7,300) → (44,900 / 6,400), larghezza 0,200 |
| RESET_N, In3.Cu | `d1b8701c-4f73-4a78-a5d5-ea05d90c35cb` | (44,900 / 6,400) → (46,900 / 6,400), larghezza 0,200 |
| PTH RESET_N lato K5 | `afb4c3cc-707d-4119-9432-7198349c7167` | (36,775 / 7,350), Ø0,450/0,200 |
| PTH RESET_N lato R8003 | `c4a4510d-6a76-4b62-bc20-a635de5a7a73` | (46,900 / 6,400), Ø0,450/0,200 |
| Ostacolo EMMC_3V3, In2.Cu | `c304d68f-dc53-4aaa-965c-7e59b7f131ae` | (43,000 / 4,800) → (39,700 / 8,100), larghezza 0,350 |
| PTH EMMC_3V3 | `64968671-2932-4574-8f01-d1a0b562afc1` | (39,700 / 8,100), Ø0,450/0,200 |

I tre raccordi B.Cu del reset sono `3bdc57fb-fb1b-5057-8194-c95ad9518155`, `b3add3e0-20ea-407a-95f7-4595df277d90` e `62682b76-caa2-4a1d-b650-5a83c58bd660`. Il replay registra gli UUID e le coordinate di pad, raccordi, vie e rami fissi prima di ogni delta, poi confronta i record PCB ricaricati. La larghezza del reset resta 0,200 mm. In1/In4 ricevono soltanto il refill. [Dati A/B e inventario delle aperture](reset-in2.json)

## Limite continuo su In2

A y5,600 mm l'asse EMMC_3V3 attraversa il bordo superiore a x42,200 mm. All'altro estremo, per passare sotto la sua via fissa occorrono 0,225 + 0,200 + 0,100 = 0,525 mm dall'asse del foro all'asse del reset. A x39,700 servirebbe quindi y ≥ 8,625 mm per l'asse e y ≥ 8,725 mm per contenere il bordo della pista. Il limite assegnato è y8,200. Anche concedendo che l'asse tocchi il bordo, mancano 425 µm. Il ramo e la sua via formano un ostacolo continuo da un bordo all'altro, con le due PTH del reset sui lati opposti. La prova copre anche percorsi obliqui o curvi. [Geometria del ramo, pad alimentati e proiezioni di ritorno](margins.json)

## Taglio, ripose e combinato

| Copia ricaricata | Aperture / reti | Coppie pregresse | Firme DRC | Esito |
|---|---:|---:|---:|---|
| Padre | 287 / 189 | 921 | 121 | K5–R8003.2 chiusa, M6–R8004.2 aperta |
| Due segmenti In3 rimossi | 288 / 190 | 920 | 123 | Persa soltanto K5–R8003.2. Le due PTH del reset risultano collegate su un solo strato |
| In2, passaggio nord iniziale e corretto | 287 / 189 | 921 | 122 | K5 ripristinata, un incrocio con la pista EMMC_3V3 |
| In2, passaggio sud iniziale e corretto | 287 / 189 | 921 | 125 | K5 ripristinata, quattro errori presso il ramo 3,3 V e la sua via |
| Ripristino degli UUID In3 dal coupon sud corretto | 287 / 189 | 921 | 121 | PCB identico al padre, tutte le 899 partizioni dei pad conservate |
| Ripristino + selettore USB | 287 / 189 | 921 + 4 USB | 121 | Tutte le 900 partizioni del padre USB conservate |
| Combinato finale con la posa C8001 già verificata | 287 / 189 | 921 + 4 USB | 121 | Coincide byte per byte con C8001 + USB archiviato nel replay precedente |

Sul nord l'incrocio è a (42,100 / 5,700) mm. Sul sud l'asse passa per il centro della via a (39,700 / 8,100) mm. La coppia di oggetti indicata da KiCad per uno dei quattro errori sud può variare fra refill e reload. I report conservano le firme per tipo, severità, UUID e XY. Il confronto dei replay esige le tre firme invarianti anche sul sud e tutte le 121 firme del padre sui coupon accettati.

La prima deviazione comune ai due percorsi passa a 530,330 µm dal sito di M6. La variante corretta porta la distanza asse–centro a 565,685 µm. Verso **il nuovo tronco** lascia quindi 240,685 µm fra rami di rame, 15,685 µm oltre il requisito di 225 µm. Il ramo 3,3 V impedisce comunque il trasferimento. Perciò il replay si arresta prima della posa della via clock. Nessun accesso In3 né chiusura M6 sono contabilizzati.

### Riferimenti e margini del sito M6

Sul coupon corretto la proiezione della pista reset su In1 perde 0,200599 mm² a nord, tutti entro 430 µm dai centri delle due PTH terminali. A sud la perdita totale è 0,369762 mm², di cui 0,169163 mm² oltre i medesimi dischi. La proiezione del lancio ipotetico B.Cu da M6 a (37,425 / 7,200) mm copre 0,135721 mm², interamente su GND In4 prima della foratura. Il riferimento dopo il nuovo antipad rimane da verificare su una riposa conforme.

Per la PTH virtuale Ø0,450/0,200 mm, il minimo corona–rame fisso è 205,090 µm su B.Cu (margine 5,090 µm su 200). Su F.Cu, In1, In2, In3 e In4 il minimo da pad, piste e vie fissi è 217,084 µm verso la via RESET_N esistente. Il minimo foro–land estraneo è 330,090 µm su B.Cu (margine 80,090 µm su 250). Le misure sui sei strati precedono la creazione di un antipad nei riempimenti e sono soltanto geometriche. L'anello nominale è 125 µm. CAM, SI e timing del clock restano aperti.

**SHA-256 del padre e del ripristino** `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. **SHA-256 del combinato consegnato** `7bbade4a5d0a87b1b085b2b1382171df4645a76dc0258a88d828a00fdbc0e9dd`. Il combinato mantiene C8001 a (30,425 / 13,575) mm e il suo raccordo GND già verificato. I poligoni In1/In4 coincidono con quelli del padre USB. [PCB del combinato](combined.kicad_pcb) · [Verifiche del combinato](combined.json)

## Gruppi della sezione dopo il ripristino

| Gruppo | Aperture | Esito |
|---|---:|---|
| EMMC_CLK M6–R8004.2 | 1 | Bloccato dal ramo 3,3 V nella riposa del reset. Anche il cammino diretto B.Cu da M6 termina sotto U8001. |
| SOC_EMMC_CLK M25–R8004.1 | 1 | U1.M25 è sul fronte e R8004 sul retro. Zero siti PTH nel lancio provato, con EXP_SPI_CLK, EXP_SPI_CS0_N e GND nel fanout riservato. |
| EMMC_CMD M26–R8002.2–M5 | 2 | Il dominio B.Cu di M5 termina senza raggiungere il pull-up. A M26 servono anche gli attraversamenti EXP_I2C_SCL/+3V58_WIFI nel campo U1. |
| EMMC_STRB H5/R8005.1–L26 | 1 | Il gruppo eMMC è continuo. L26 ha zero siti PTH e il fanout interessa EXP_I2C_SCL e +3V58_WIFI. |
| EMMC_D0 A3/R8001.2–J25 | 1 | Gruppo eMMC continuo. J25 richiede l'escape U1. Il sito distinto presso A3 è occupato da LCD_BL_PWM F.Cu, con soli 52,574 µm di spazio dalla corona. |
| EMMC_D1 A4–J26 e D2 A5–H25 | 2 | Pad SoC isolati nel fanout condiviso, senza siti PTH nello screening. Nessun contatto con un'altra isola nel modello posteriore locale di A4/A5. |
| EMMC_D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26 e D7 B6–H27 | 5 | Le cinque uscite B2–B6 sono chiuse dai land circostanti anche togliendo dal modello tutto il rame instradato. I lanci dal SoC restano nell'escape condiviso. |
| EMMC_IO_1V8, C6–banco C8003/P3/P5 | 1 | L'uscita diretta B.Cu sul padre termina senza contatto al banco. Il registro conserva la richiesta al titolare FLASH per la riposa del ritorno E7. |
| EMMC_IO_1V8, U1.1F14–R8001.1 | 1 | Il lancio ricade nell'interfaccia U1/PWR. Nel filtro PTH intervengono +3V3_IO, GND e PMIC_SDA. |
| EMMC_VDDI C2–C8001.1 | 1 | Il varco fra i land lascia 57,1 µm per 200 µm richiesti. La PTH centrata lascia 150 µm di spazio rame. Le pose C8001 conservano il ritorno, ma C2 resta isolato. |
| GND U8001.C4, N2, N5 | 3 | Tre sfere isolate. I land racchiudono ciascun lancio B.Cu anche nel modello con le sole piazzole. Le tre PTH centrate della prova precedente introducono 12 firme DRC. |
| EMMC_RESET_N, EMMC_3V3, gruppo VCCQ cablato e ritorni locali | 0 locali nei gruppi già uniti | Verificati K5–R8003.2, sette coppie VCC, quattro dal banco VCCQ e otto ritorni C8001.2. L'intero confronto delle partizioni comprende anche le interfacce alle altre sezioni. |

Lo screening diretto usa un quadrato di ±4 mm per ciascuna delle 16 sfere su B.Cu e la proiezione della pista da 0,20 mm. Il modello ammette 1 µm di tolleranza numerica a favore del passaggio e trascura i vincoli addizionali dei fori e dei ritorni. Un dominio chiuso senza altri contatti esclude il raccordo diretto nella geometria esaminata. Un dominio che tocca il bordo richiede ulteriori verifiche prima della posa. Il replay del filtro sui sei strati ha rigenerato le 27 prove con rame fisso. [Domini e UUID per sfera](surface.json) · [Inventario e lanci su sei strati](../CMD-CLK.md)

Per C6 è stata provata anche l'omissione virtuale del solo raccordo GND di E7, UUID `4c50e1f7-d80e-4ced-8277-663f7ee12f3f`, da (37,750 / 10,250) a (37,700 / 9,850) mm. Il dominio d'uscita resta circoscritto a x36,665–37,354 / y10,654–11,335 mm. Le omissioni singole nel modello B.Cu sono 31 per C6 (E7 incluso), 45 per M5 e 65 per M6. Nessuna raggiunge il bordo o un altro gruppo della stessa rete. Gli UUID, le coordinate e l'esito di ciascuna prova sono nel file dei domini. Il rame degli altri titolari è rimasto al suo posto.

## Ore e ripetibilità

Il tempo CAD trascorso dal primo taglio alla verifica finale del secondo combinato è circa **0,14 h**, comprese generazione, DRC, refill e reload. I due replay si sono sovrapposti nel tempo. I PCB delle varianti e del combinato coincidono byte per byte tra le due directory private. Anche inventario CMD/CLK, 27 screening, partizioni e prove C8001/USB coincidono con la precedente consegna. L'unica differenza osservata nei report A/B riguarda il testimone DRC sulla PTH 3,3 V del coupon sud respinto. [Firme differenti nei due replay](replay-drc-difference.json)

**MEMORY, esito separato.** Il registro corrente indica SECTION-MEMORY sospesa. Nell'archivio F3 isolata chiude U2.F3–L403.2 con 286 aperture. Foro–pad verso G3 265,389 µm, margine geometrico 15,389 µm sul minimo. Il combinato F3+U3 già revisionato ha 285 aperture. La conferma CAM resta aperta e queste chiusure sono escluse dal saldo STORAGE. [Prova F3 isolata e revisione del combinato](../MEMORY-F3-REPLAY.md)

## Riproduzione

Dalla radice del repository, con KiCad CLI e pcbnew 10.0.7, Python e jq. Per un ambiente KiCad montato esternamente, impostare `CAD_MOUNT` sul percorso interno e `KICAD_CLI` e `KICAD_PYTHON` sui wrapper della stessa directory privata.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/section-storage
export CAD_SCRATCH="$(mktemp -d)"
bash "$r/cmd_clock_replay.sh" "$CAD_SCRATCH"
bash "$r/reset-in2/trials.sh"
python3 "$r/reset-in2/compare.py" "$CAD_SCRATCH" "$r/reset-in2"
cmp "$CAD_SCRATCH/reset-combined/phy-joint.kicad_pcb" "$r/reset-in2/combined.kicad_pcb"
```
