# SECTION-STORAGE · RESET_N su In3 e accesso locale al clock M6

**SOSPESO.** U8001.K5–R8003.2 è ripristinata. Sul coupon M6 il clock raggiunge un’uscita In3 lunga 0,475 mm. R8004.2 a (47,990 / 19,000) mm rimane fuori finestra. Restano 19 aperture STORAGE e 287 globali su 189 reti. **Nuove chiusure in copia 0, adottate 0.**

| Consegna su copia privata | Risultato dopo refill e reload | SHA-256 PCB |
|---|---|---|
| [Combinato verificato con il solo reset riposato, C8001 e USB](combined/phy-joint.kicad_pcb) | 121 firme del padre, 921 coppie pregresse, quattro USB. Piani identici al controllo C8001 + USB. | `fd0a71f9207c4aec83f1d4b9e5ab0295f40932769d67fed0a6921b36b6db85aa` |
| [Coupon di accesso M6 sul medesimo combinato](m6-usb/phy-joint.kicad_pcb) | 121 firme conservate e un’estremità libera prevista. Continuità M6–uscita In3. Il refill cambia anche frazioni di µm² dei piani all’esterno della finestra. | `bc5ef8fd91c71a2e0058f68ff4f49617fd90b3de6aad099aa9f622974b3f46d8` |
| Padre C1612 + R1503 e rollback dal coupon M6 senza selettore | Identità byte per byte dopo rimozione dei dieci oggetti di prova e ripristino della diagonale originale. | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |

## Presa in carico e perimetro

Il 10 dicembre 2026 la nota `ADAPT-e16eaa2a09a24c11` risultava pubblicata in `origin/hardware@411b5b60e7d7568d1a66c9447a8b69f4d5f3b641`. L’intero BACKLOG operativo e quello del riferimento Git avevano lo stesso SHA-256 `8c5a8e9944c501fbb2d466866ad32095e39e1c8f3758551750191d7450469b84`. Entrambi i lock, SECTION-STORAGE e zona-sezione-STORAGE, assegnavano il worktree e il padre `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26` a phoenix-server. Il manifest C1612 + R1503 aveva SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il branch ripartiva dalla consegna STORAGE `e1f790f7`.

Prima del taglio risultavano due worktree registrati, quello operativo e quello STORAGE. Il Mac era fermo, gli altri sei lotti di sezione erano sospesi e il controllo dei processi locali non rilevava editor PCB o DRC attivi. Erano disponibili 4,1 GiB su disco e 9,3 GiB di memoria. La nota copriva l’intera finestra x36,40–39,45 e y6,40–7,90 mm per questa diagonale e il lancio M6. La sovrapposizione con C2/C4 dello stesso server è stata usata in sequenza. Sono rimasti fissi C2/C4, l’escape U1 di codex-root, il ritorno E7 e le interfacce FLASH, MEM, PWR, RADIO e UART/PERIPHERALS–IO. È stata usata una nuova directory privata per ogni replay.

La [prova precedente su In2](../reset-in2/README.md) rimuoveva anche il secondo segmento In3 e si arrestava contro EMMC_3V3. Questa prova mantiene quel segmento e le PTH esistenti, cambia direzione al lancio di K5 e conserva il reset sul suo strato originale.

## Oggetti e prove A/B

Prima di ogni delta il replay registra SHA sorgente, UUID, reti, strati, dimensioni e coordinate dei pad e delle piste interessate, con l’elenco delle rimozioni, aggiunte e ripristini. L’evidenza include le 121 firme del padre per tipo, severità, UUID e XY, i gruppi persi al taglio e gli estremi delle 19 aperture della sezione. [Inventario, firme e risultati per coupon](batch.json)

| Oggetto | UUID | Geometria in mm |
|---|---|---|
| Diagonale RESET_N sostituita, In3.Cu | `84b1f29e-bcea-4b60-9b77-8e69903c2176` | (36,500 / 7,300) → (44,900 / 6,400), larghezza 0,200 |
| PTH fissa di K5 e PTH fissa lato R8003 | `afb4c3cc-707d-4119-9432-7198349c7167`, `c4a4510d-6a76-4b62-bc20-a635de5a7a73` | (36,775 / 7,350) e (46,900 / 6,400), Ø0,450/0,200 |
| Tronco fisso dopo il giunto | `d1b8701c-4f73-4a78-a5d5-ea05d90c35cb` | In3 da (44,900 / 6,400) alla PTH di R8003 |
| Pad clock M6 e R8004.2 | `1edfdd3d-fc59-4bf4-b614-e2ea91922c68`, `fa8f621c-6a23-4afe-ade3-83b8508320ee` | B.Cu, (37,250 / 6,750) e (47,990 / 19,000) |

La pista da 0,200 mm segue i vertici della nota. Da (39,300 / 7,000) ricalca la diagonale del padre fino al giunto. I cinque strati diversi da In3 hanno istruzioni Gerber identiche al padre sul coupon solo reset, esclusi i timestamp. Su In3 il confronto verifica le capsule collineari del tratto ricalcato e l’ingombro dell’intera variazione. Piazzamento, fori, contorno, stack e regole sono verificati rispetto al rispettivo controllo.

| Prova ricaricata | Aperture / reti | Coppie pregresse | Firme DRC | Gruppi fisici di pad |
|---|---:|---:|---:|---:|
| Padre | 287 / 189 | 921 | 121 | 899 |
| Solo taglio della diagonale | 288 / 190 | 920 | 123 | 900 |
| Reset riposato | 287 / 189 | 921 | 121 | 899 |
| Reset riposato + C8001 + USB | 287 / 189 | 921 + 4 USB | 121 | 900 |
| Reset e M6 | 287 / 189 | 921 | 122 | 899 |
| Reset e M6 + C8001 + USB | 287 / 189 | 921 + 4 USB | 122 | 900 |
| Rollback dal coupon M6 | 287 / 189 | 921 | 121 | 899 |

Il taglio divide soltanto K5–R8003.2. La riposa riunisce i due pad attraverso le PTH e i raccordi B.Cu originari. Le partizioni dei pad dei coupon restaurati coincidono integralmente con i rispettivi controlli. La posa C8001 e il selettore provengono dal combinato precedente con SHA-256 `7bbade4a5d0a87b1b085b2b1382171df4645a76dc0258a88d828a00fdbc0e9dd`.

Sul coupon M6 il lancio parte dal centro del pad su B.Cu, passa per (37,250 / 7,025) e raggiunge la PTH a (37,425 / 7,200). Il tronco In3 termina a (37,425 / 7,675). KiCad segnala `track_dangling` sul tronco `0553ba6e-910d-50a6-9bfc-956752fda0dc`, con XY di rapporto (37,425 / 7,200). Il controllo dell’isola include entrambe le piste B.Cu, la via e il tronco In3. Per le aperture KiCad può scegliere oggetti diversi della stessa rete fra due avvii. Il replay confronta i conteggi per rete e tutte le partizioni fisiche oltre alle firme esatte delle violazioni.

## Rame esportato, fori e ritorni

I sei Gerber X2 e le forature metriche Excellon sono rigenerati dal PCB ricaricato. Il coupon reset conserva tutte le forature. M6 aggiunge un unico foro PTH da 0,200 mm e una corona Ø0,450 sui sei strati. L’anello nominale è 125 µm. Il minimo globale foro–land è 330,090 µm verso U8001.M7, con 80,090 µm sul minimo di 250. Anello e distanze sono geometrici. La registrazione, il diametro finito e la recessione del rame richiedono conferma CAM.

| Distanza minima del clock | Misurata | Richiesta |
|---|---:|---:|
| Corona M6–nuovo tronco RESET_N su In3 | 293,718 µm | 225 µm |
| Corona–rame fisso su F, In2, In3 | 217,083 µm, verso la PTH del reset | 200 µm |
| Corona–piano GND su In1 e In4 | 200,500 µm | 200 µm |
| Corona–rame su B | 205,090 µm, verso M7 | 200 µm |

L’asse del reset passa a 618,718 µm dal centro M6. I minimi comprendono il lancio B e l’uscita In3. Il nuovo reset conserva almeno 207,666 µm dagli altri conduttori In3 estranei al clock.

| Proiezione delle piste su In4 nel coupon M6 | Scoperta entro gli antipad terminali | Scoperta totale fuori | Scoperta aggiuntiva fuori rispetto al padre |
|---|---:|---:|---:|
| RESET_N In3 | 0,203009 mm² | 0 | 0 |
| RESET_N B | 0,201383 mm² | 0,001606 mm² preesistenti | 0 |
| CLK B | 0,106780 mm² | 0 | 0 |
| CLK In3 | 0,100292 mm² | 0 | 0 |

La maschera terminale usa la forma reale dell’apertura isolata della PTH di R8003 su In4, traslata sui terminali della rete. Il confronto delle piste e dei pad fissi su In1 e In4 trova una perdita di 0,009995 mm² sotto il pad M6, interamente dentro il proprio antipad. Tutte le altre proiezioni fisse conservano il riferimento.

Sui Gerber dei piani il refill della PTH produce differenze anche lontano dal lancio. L’integrazione esatta delle regioni X2 sulla griglia di 1 nm dà, fuori finestra, **0,059518 µm² persi e 0,088028 µm² guadagnati su In1**, **0,037298 µm² persi e 0,086400 µm² guadagnati su In4**. Il limite di sagoma è stato applicato senza introdurre una tolleranza d’area. Per questo la consegna di conservazione usa il combinato con il solo reset. M6 resta una prova di accesso locale con estremità libera. La PTH e le regole dei piani sono fisse nella nota. [Differenze sui piani esportati](plane-export.json)

## Classificazione delle 19 aperture

Il controllo finale esamina tutti i pad e le piste delle reti aperte su tutti gli strati, includendo i loro bounding box come sovrastima del contatto con la finestra. Vi arriva al massimo una partizione di pad per rete. Per GND i tre pad isolati sono interamente esterni. Accorciare, allungare o piegare diversamente l’uscita In3 entro questi bordi lascia fuori il secondo gruppo del clock. [Estremi DRC, UUID e contatti per gruppo](batch.json)

| Gruppo | Aperte | Esito nella sezione |
|---|---:|---|
| EMMC_CLK M6–R8004.2 | 1 | Accesso M6 verificato. Chiusura bloccata dal lato R8004.2 esterno alla finestra. |
| SOC_EMMC_CLK M25–R8004.1 | 1 | Entrambi i gruppi fuori. Il lancio M25 ricade nel fanout U1 condiviso. |
| EMMC_CMD M5–R8002.2–M26 | 2 | Solo M5 entra nella finestra. Il pull-up è a (45,990 / 2,000) e M26 a (49,000 / 19,000). |
| STRB H5/R8005.1–L26 | 1 | Ramo eMMC continuo. Il lancio L26 e gli attraversamenti EXP_I2C_SCL e +3V58_WIFI sono fuori perimetro. |
| D0 A3/R8001.2–J25 | 1 | Gruppi esterni. Il sito storico da A3 interferisce con LCD_BL_PWM e J25 richiede l’escape U1. |
| D1 A4–J26, D2 A5–H25, D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26, D7 B6–H27 | 7 | Per ciascuna coppia entrambe le isole sono esterne. Gli accessi B2–B6 sono inoltre racchiusi dai land e i lanci SoC interessano la riserva U1. |
| VCCQ C6–banco e 1F14–R8001.1 | 2 | Solo il gruppo principale arriva presso la finestra. C6 richiede la finestra FLASH/E7 e 1F14 l’interfaccia U1/PWR. |
| VDDI C2–C8001.1 | 1 | Entrambi i gruppi esterni. Il varco storico presso C2 offre 57,1 µm per 200 µm di pista, la PTH centrata lascia 150 µm per 200 µm richiesti. |
| GND C4, N2, N5 | 3 | Tre sfere isolate esterne. Le PTH centrate della prova archiviata introducevano dodici firme DRC. |

Sono verificati sul combinato anche gli otto pad del gruppo VCC con R8007.2, il banco VCCQ di C8003.1 con P3/P5 e gli otto ritorni U8001 raggiunti da C8001.2. Gli screening precedenti restano consultabili per UUID e geometria. [Prova su In2 e domini B.Cu](../reset-in2/README.md) · [Inventario CMD/CLK](../CMD-CLK.md)

**MEMORY.** Nel registro pubblicato la sezione è sospesa. Il replay F3 isolato già archiviato lascia U3 aperta e misura 265,389 µm foro–pad verso G3, margine geometrico 15,389 µm. Il combinato F3 + U3 e la revisione CAM rimangono separati dal saldo STORAGE. [Riscontro F3 e revisione del combinato](../MEMORY-F3-REPLAY.md)

## Riproduzione

Dalla radice del repository, con KiCad CLI/pcbnew 10.0.7 e una directory privata vuota. In ambiente KiCad montato esternamente, impostare `CAD_MOUNT`, `KICAD_CLI` e `KICAD_PYTHON` sul mount e sui due wrapper corrispondenti. L’esportatore Gerber richiede una directory temporanea scrivibile.

```sh
export CAD_SCRATCH="$(mktemp -d)"
bash hardware/phoenix-g1/migration-rk3562/review/section-storage/reset-in3/run.sh
```

Il comando ricostruisce i coupon, riapre entrambi i progetti consegnati e confronta PCB, misure sui piani, hash degli export normalizzati e rapporto di lotto. I due PCB senza USB sono riproducibili separatamente. SHA-256 solo reset `da9fbf81eb8a5dd1f47e92a3e8267fefb94718b2cf4d4a03e17189ccb8051105`, reset + M6 `35acbd06fb4bfaef22d4c815dae288bef93aff4c3ea2e40633533f147a93cd40`. Nel primo controllo USB è emersa una configurazione KiCad predefinita caricando un PCB con nome diverso dal progetto. I replay consegnati caricano il progetto omonimo e verificano pro e dru rispetto al padre di ciascun coupon.

Tempo CAD trascorso il 10 dicembre 2026 dal primo taglio (18:04 UTC) all’ultimo replay completo (18:16 UTC), circa **0,20 h**. Include generazione, DRC, refill, reload, export e controlli, con alcune letture su copie distinte in parallelo. Il replay finale in directory vuota ha restituito codice 0. I due PCB consegnati, il rapporto di lotto e le misure sui piani coincidono byte per byte con le evidenze conservate. Il rollback coincide con il PCB del padre.
