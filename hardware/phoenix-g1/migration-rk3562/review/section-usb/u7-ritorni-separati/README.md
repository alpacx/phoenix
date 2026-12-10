# SECTION-USB · ritorni separati per U7.8 e U7.3

**Sezione sospesa.** Sul combinato privato il ritorno frontale di U7.8 scende da 1,891421 a **0,650000 mm** fino al centro della propria PTH. U7.3 conserva 1,091421 mm fino alla sua PTH. I due percorsi condividono 0 mm di pista. USB_CC2 conserva la continuità fra J1.B5, U9.5 e U6.1 con un aumento di 0,331371 mm. Saldo netto sulla copia **0 chiusure nuove**, saldo adottato **0**. Restano 287 aperture su 189 reti. [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure per stadio e hash](summary.json)

## Presa in carico e perimetro

Il registro operativo e la versione pubblicata a `origin/hardware` (`9ed6d9bd9e268638b5a9eee32afe655de17dc5a8`) hanno SHA-256 `cc14b1dc320a8f6e0a186087995558314a791c4e80ff917bf84a0cd1253a7e95`. La riga *In lavorazione*, la coda e i due lock SECTION-USB e zona-sezione-USB concordano su phoenix-server e sul worktree feature/section-usb. I file owner hanno entrambi SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64` e il riferimento pubblicato danno lo stesso SHA del PCB adottato.

La nota **ADAPT-00911e1159d479ed** autorizza il segmento B.Cu di USB_CC2 e il ponte F.Cu di GND nella finestra **x10,04–11,81 e y18,72–20,51 mm**. Il test di differenza geometrica comprende le corone su tutti e sei gli strati. Le estremità esterne del segmento CC2 conservano larghezza, asse e copertura di rame durante il taglio. Il confronto integrale degli oggetti per UUID, della geometria immutabile, del progetto e delle regole controlla piazzamenti, fori meccanici, contorni, stack e impostazioni delle zone.

Il Mac è fermo. Cinque altre sezioni server risultano sospese e PERIPHERALS pronta per integrazione. Le finestre terze attive U2.G9 e U2.T9 sono esterne anche in proiezione. La riserva lato connettore oltre i due oggetti, il fanout U1, STACK e le interfacce PWR/IO rimangono in carico ai rispettivi titolari. La revisione CAM MEMORY è separata. Il lavoro precedente su U7 trasferiva una PTH comune. Questa prova mantiene quella PTH e crea la discesa dedicata dopo la riposa di CC2. [Consegna di partenza](../u7-uscite-tx1/README.md)

All'avvio erano disponibili due CPU, 9,3 GiB di RAM e 1,4 GiB su disco. La coda indicava SECTION-USB come unico esecutore e l'ispezione dei processi visibili non rilevava altri processi CAD. Ogni riproduzione estrae i dati versionati in una directory privata nuova con modo 0700. Prima di ogni taglio, aggiunta e inverso controlla lock KiCad e descrittori di scrittura visibili sul PCB sorgente e registra oggetti, reti, UUID, XY, ingombri, strati, larghezze e operazione prevista. [Inventari pre-delta, partizioni di pad e firme DRC](evidence.zip)

## Taglio e ripristino

| Stadio dopo refill e ricarica | Aperture / reti | Isole di pad | Firme DRC | Esito |
|---|---:|---:|---:|---|
| Adottato | 287 / 189 | — | 121 | Verificati conteggi per rete e firme dell'archivio. |
| A, combinato U7 precedente | 287 / 189 | 573 | 123 | Due firme pregresse dei lanci U6.16/17 in aggiunta alle 121. |
| Taglio centrale CC2 | 288 / 190 | 574 | 125 | J1.B5 si separa da U9.5 e U6.1. Compaiono due avvisi temporanei sui monconi. |
| Riposa CC2 | 287 / 189 | 573 | 123 | Tornano tutte le relazioni fra pad di A, incluso J1.B5–U9.5–U6.1. |
| Taglio del ponte GND | 288 / 189 | 574 | 123 | U7.8 si separa dai 589 pad dell'isola restante, compreso U7.3. |
| B, ritorni separati | 287 / 189 | 573 | 123 | U7.8 rientra nell'isola da 590 pad attraverso la nuova PTH. |
| Inverso GND, poi inverso CC2 | 287 / 189 | 573 | 123 | Riprodotti in ordine i byte dello stadio CC2 e di A. |

Il segmento CC2 `39a1babf-5dd2-4d91-8349-1e7e0d4e2b93` largo 0,200 mm collegava (9,600; 19,150) e (13,250; 19,150). Il replay conserva i due tratti esterni e introduce i vertici (10,150; 19,150), (10,550; 19,550), (11,300; 19,550) e (11,700; 19,150). La lunghezza passa da 3,650000 a 3,981371 mm. Prima della riposa, la corona proposta interferiva per 0,125 mm con CC2 sul retro.

Il ponte GND `a6f31709-5793-5278-bc53-c9b405727aef` collegava U7.8 (11,000; 19,600) a U7.3 (11,000; 20,400). Il nuovo segmento da 0,200 mm `a7f02f68-ac55-52fa-99ac-5386db9a8e7a` collega U7.8 alla PTH `a118102f-2191-516f-8484-b0be986b551a` a (11,000; 18,950). U7.3 raggiunge la PTH `3288e1ee-6b7d-4c42-89e5-52288682b18f` a (11,100; 21,450).

Il replay confronta le partizioni complete per rete con A e verifica anche la partizione dei pad comuni con il padre adottato. Le 921 coppie pregresse e i quattro controlli del selettore passano anche nei due stadi di taglio. I controlli dedicati su CC2 e U7.8 individuano entrambe le interruzioni. Le 123 firme finali coincidono con A per tipo, severità, UUID e XY.

| PCB | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Controllo A / inverso completo | `dd062aede1c8ebb538c407ee0c4e347477241e160fd959ca7a63c3bafd467cc6` |
| Sola riposa CC2 / inverso GND | `fb637397c666e5a7c8ba075a7c1309babbec0a1189f5535a8114c6023c0334ce` |
| Combinato privato B | `a574571a9f8908a2d7f0d98259575d312715b65df2b39ffc39cdccbfb5351a6d` |

## Gerber, Excellon e ritorni

| Misura nominale sul combinato | Risultato | Criterio |
|---|---:|---:|
| U7.8 / U7.3 fino al rispettivo centro PTH | 0,650000 / 1,091421 mm | ≤ 0,651 / 1,092 mm |
| Aumento lunghezza CC2 | 0,331371 mm | ≤ 0,332 mm |
| Nuova corona–CC2 F.Cu / B.Cu | 0,225 / 0,275 mm | ≥ 0,200 mm |
| Diagonale CC2 presso il land C604.2 | 0,368112 mm | ≥ 0,200 mm |
| Minimo foro–land estraneo sui sei strati | 0,443191 mm, F.Cu | ≥ 0,250 mm |
| TX1 P / N, lunghezza delle sagome frontali | 1,200 / 1,200 mm | ≥ 1,200 mm |
| Distacco fra sagome / da rame estraneo P / N | 0,300 / 0,300 / 0,200 mm | ≥ 0,300 / 0,200 / 0,200 mm |

Entrambe le corone GND ricadono integralmente sui piani plottati In1 e In4. In4 copre l'intera larghezza dei cinque segmenti CC2, In1 copre il raccordo U7.8 fino al foro e le due sagome TX1. La proiezione di 5.118 piste fisse su In1 e 3.072 su In4 perde **0 µm²** di riferimento aggiuntivo. Il nuovo foro dista almeno 0,350 e 0,950 mm dai rispettivi insiemi di piste fisse. L'Excellon aggiunge un solo colpo PTH Ø0,200 mm e conserva tutti i colpi NPTH. La corona Ø0,450 mm fornisce un anello nominale di 0,125 mm. La risposta ESD, l'impedenza differenziale e le tolleranze CAM effettive richiedono qualifica separata. [Gerber e forature dei tre stadi](artwork.zip)

Come controllo di sensibilità, sui Gerber finali è stata traslata virtualmente la sola sagoma della corona di ±25 µm in Y. Con −25 µm il distacco frontale arriva al limite di 0,200 mm e il raccordo rettilineo richiederebbe 0,675 mm, oltre il limite di 0,651 mm. Con +25 µm i distacchi fronte e retro risultano entrambi di 0,250 mm. Il PCB consegnato usa il sito nominale prescritto.

## Classificazione della sezione

Il DRC del padre, le partizioni e gli ingombri dei pad e del rame danno 32 aperture dedicate USB-C più due add-on su 23 reti. Anche il controllo conservativo con rettangoli di ingombro rileva al massimo un'isola per rete nella finestra. Su A e B vi arrivano soltanto U7.1 (TX1 P), U7.2 (TX1 N), U7.4 (RX1 P) e C604.2 (TX2 N), ciascuno su una rete diversa. Tutti gli UUID e gli estremi sono in `final/usb-islands.json` nell'archivio evidenze. [Ostacoli e interfacce già inventariati](../README.md#classificazione-delle-aperture)

| Gruppo | Aperture | Classificazione e causa |
|---|---:|---|
| USB2 locale | 3 | Bloccato. J1.A7/B7 forma un'isola DM separata da U9.2. J1.B6, J1.A6 e U9.1 sono tre isole DP. La riposa presso J1 attraversa il ponte DM e richiede il corridoio J1–U9 riservato. |
| TX1 e TX2 lato J1 | 4 + 4 | Bloccati. Le uscite TX1 di U7 sono verificate come sagome. J1.A2/A3 e C601/602.2 sono fuori finestra. Per TX2 entra solo C604.2, separato da U8.2 e J1.B3. U8.1, J1.B2 e C603.2 restano separati. |
| RX1 e RX2 lato J1 | 4 + 4 | Bloccati. La finestra raggiunge solo U7.4 sul gruppo RX1 P. I contatti J1.B11/B10 e A11/A10, gli altri pad di protezione e le uscite mux U6.14/15/18/19 richiedono il corridoio USB riservato. |
| Mux TX1/TX2–condensatori | 2 + 2 | Bloccati. I lanci U6.16/17 conservano l'accesso a B.Cu. C602/601.1 e i gruppi U6.20/21–C604/603.1 richiedono la finestra mux/STACK. |
| USB2 e SS lato U1 | 2 + 4 | Bloccati. U9.1/2–U1.AF27/26 e U6.6/7/9/10 verso AD26/27 e AB26/27 terminano su sfere isolate nell'escape U1. |
| VBUS detect e bypass analogici | 1 + 2 | Partitore e due gruppi bypass locali verificati. Bloccati gli accessi a U1.1P14, 1L14 e 1M15. I rail analogici condivisi attraversano anche l'interfaccia PWR. |
| Add-on USB | 2 | Bloccato. J3.19/21 e U1.AE27/26 richiedono le interfacce IO e U1. |
| CC1/2, orientamento, selettore, protezione e alimentazione locale | 0 dedicate | Verificati i gruppi pregressi, inclusi U9.3/8, i ritorni U7.3/8, VBUS_RAW, VBUS_PROTECTED e USB_SHIELD. I rami remoti di rail e GND sono assegnati alle sezioni adiacenti. |

## Riproduzione

Dalla radice del repository, col runtime KiCad 10.0.7 ARM64 del server, eseguire il replay. Il comando stampa la directory privata con tutti gli stadi ricaricabili e i DRC nativi. Confronta riepilogo, archivi e PCB finale con questa consegna. Per gli artwork il confronto elimina solo le righe con data di generazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u7-ritorni-separati/replay.sh
```

Due estrazioni indipendenti hanno riprodotto byte per byte i sette PCB privati, il riepilogo, le firme archiviate e gli artwork normalizzati. Il controllo A ha riprodotto inoltre i sei Gerber e i due Excellon della consegna precedente. Tempo CAD trascorso dalla prima copia al confronto conclusivo del 10 dicembre 2026 **0,0861 h** (5 min 10 s, 21:46:03–21:51:13 UTC).
