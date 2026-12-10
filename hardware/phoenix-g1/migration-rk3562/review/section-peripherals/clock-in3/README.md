# SECTION-PERIPHERALS · clock SPI di J3 su In3

**PRONTO per revisione del lotto ADAPT-a430c9fa1ccd41fc.** Il distacco CS0–CLK resta ≤205 µm per **0,481225 mm** contro il massimo di 0,520 mm. Il clock J3.31–U1.AE16 torna continuo. Il gruppo CS0 J3.34/U1.AG17/R2103.1 e i due accessi UART sul retro di J3 sono verificati. Il saldo richiesto e misurato è **0 nuove chiusure su copia, 0 adottate**. La scheda conserva 287 aperture su 189 reti. [PCB combinato](combinato/phy-joint.kicad_pcb) · [Misure sul plot](evidenze/cam.json) · [Connettività e firme](evidenze/checks.json)

## Presa in carico e perimetro

Il 10 dicembre 2026 la riga SECTION-PERIPHERALS era «In lavorazione» per phoenix-server, su feature/section-peripherals. Il registro del worktree hardware e il blob di origin/hardware alla revisione `0aa74b75680eee661e0b8fd8d919780ead1688a8` avevano entrambi SHA-256 `7da4717bcdf457bd8477ae26c304f8511188b263087e30264e1f77ed310b542a`. La consegna di partenza del feature è `0f3dc64a5ee18f74e6b897c575b428816ee26891`. Il PCB C1612+R1503 estratto per il DRC coincide con i blob del padre d58ae00d e di origin/hardware. Le due prove precedenti riposavano CS0. Questa prova mantiene quella posa e interviene sul clock. [Consegna precedente](../cs0-clock/README.md)

La coda indicava SECTION-PERIPHERALS come unico esecutore. Entrambi i lock di sezione e zona riportavano phoenix-server, subentro UART e IO locale, riferimento 8e981824. Anche gli altri sei lock di sezione erano assegnati al server e le sei sezioni risultavano sospese. La delega IO di codex-root esclude U1 e PHY. La finestra autorizzata x66,87–67,39 e y1,09–1,34 mm è interamente su In3 e termina 10 µm prima della riserva UART. Le riserve attive U2.G9 e U2.T9 si fermano rispettivamente a x34,60 e x32,75. La finestra riguarda la differenza di rame. La pista originaria è più lunga e mantiene i due tratti esterni anche al taglio.

La prova si è svolta in una directory privata nuova, permessi 0700, con KiCad CLI/pcbnew 10.0.7 ARM64, due CPU, 9,3 GiB di RAM disponibile e 1,7 GiB liberi sul volume. Prima del taglio il controllo tramite lease Linux in lettura è riuscito sia sul coupon sorgente sia sulla sua copia. Il kernel esclude così un descrittore aperto in scrittura su quei file. Il delta acquisisce nuovamente il lease sul file di ingresso di ciascun passaggio e scrive lo stadio successivo su un file distinto.

## Oggetti e riposa

| Oggetto | UUID originario | Posizione prima della prova (mm) |
|---|---|---|
| EXP_SPI_CLK · In3.Cu · larghezza 0,200 mm | 40624db3-1e93-5954-adbc-424e44b0cac8 | (62,200, 1,200) → (67,740, 1,200) |
| J3.31 · CLK | f66b6e86-da3a-42a5-8a23-5deec30b288e | (69,700, 1,145) |
| U1.AE16 · CLK | 4ad6af83-1a60-4dec-856e-cedc5f273388 | (44,000, 25,500) |

Fra gli estremi fissi, i vertici in mm sono (66,970, 1,200), (67,070, 1,230), (67,230, 1,230) e (67,290, 1,200). Il taglio conserva i due rami esterni. La riposa aggiunge le tre pennellate centrali. L'inverso reinserisce il record originario. Tutti gli altri record di rame, i componenti, i pad, le vie, le forature, i contorni e le regole del coupon sono stati confrontati. Le due porzioni esterne coincidono geometricamente anche ai giunti. Sia il tratto centrale originale sia quelli sostitutivi, espansi del raggio di 100 µm, rientrano nella finestra. Gli inventari riportano anche il CS0 fisso, i vicini, gli strati, gli UUID, le XY e lo SHA-256 dello stadio immediatamente precedente. [Prima del taglio](evidenze/gap-before.json) · [Prima della riposa](evidenze/candidate-before.json) · [Prima dell'inverso](evidenze/undo-before.json)

## Misure di fabbricazione e ritorno

| Misura sul rame esportato | A · shoulders | B · combinato | Limite del lotto |
|---|---:|---:|---:|
| Lunghezza proiettata con distacco ≤205 µm | 0,531225 mm | **0,481225 mm** | ≤0,520 mm |
| Minimo su x62,370–66,870 mm | 535,938 µm | **535,938 µm** | ≥530 µm |
| Distacco locale minimo fra bordi | 200,000 µm | **200,000 µm** | ≥200 µm |
| Lunghezza del clock fra gli estremi | 5,540000 mm | **5,551485 mm** | aumento ≤0,012 mm |
| Margine GND In4 oltre la larghezza del clock | 185,655 µm | **185,655 µm** | copertura completa |

Sul Gerber In3 la proiezione richiesta va da x62,200 a x67,740. Per ogni coppia di pennellate il controllo interseca con una verticale le diagonali e i due dischi terminali, trova il minimo della distanza verticale sul dominio comune e unisce gli intervalli sotto soglia. Sul combinato ne rimane uno solo, da **x67,258775 a x67,740000 mm**. Il margine sul limite di lunghezza proiettata è 38,775 µm. Il margine sull'allungamento del clock è 0,515 µm. Il minimo locale di 200 µm è al limite nominale. Diafonia, timing e tolleranze CAM del fabbricante restano da qualificare. [Calcolo sulle pennellate Gerber](plot_clock.py)

Dopo refill ordinario e reload, la differenza simmetrica fra i piani GND A e B è 0 µm² sia su In1 sia su In4. La perdita aggiuntiva di riferimento sotto tutte le piste fisse è quindi zero. Il controllo nativo copre l'intera larghezza del nuovo clock. Dei sei Gerber rame e del profilo cambia soltanto In3. Il file Excellon a intestazione minima è identico byte per byte alla consegna precedente, SHA-256 `9324a9b7862743a337d9574c4af869ba20abbdc3c6add548ebaa1ee2cc07f333`. Anche il secondo export con attributi di foratura coincide dopo normalizzazione delle date. [Gerber ed Excellon A/B](evidenze/cam.zip)

## DRC, continuità e inverso

| Stadio dopo refill e reload | Partizioni | Aperture / reti | Firme DRC | SHA-256 del PCB |
|---|---:|---:|---:|---|
| Padre adottato C1612+R1503 | 899 | 287 / 189 | 121 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A · shoulders con USB e accessi UART | 900 | 287 / 189 | 123 | `1638a502e46da1da1e5797695b495318dd97f04842e05b170a553e328be2cc0a` |
| Taglio privato | 901 | 288 / 190 | 125 | `d4e6ea33d81c84be7e407808ffee0003d1583937712e55d81944540a9f7e357d` |
| B · combinato | 900 | 287 / 189 | 123 | `7afbd91e2e2786f863f558e9ef335cb40b129b9e7d7b9b857a5e6e71c451e947` |
| Inverso | 900 | 287 / 189 | 123 | `1638a502e46da1da1e5797695b495318dd97f04842e05b170a553e328be2cc0a` |

L'unica relazione persa al taglio e ripristinata su B è J3.31–U1.AE16. I 921 controlli di coppia e i quattro controlli USB passano anche al taglio. La verifica del clock è aggiuntiva. Tutte le partizioni di B coincidono con il controllo USB ricostruito dal padre adottato. Il confronto dei multinsiemi DRC verifica tipo, severità, UUID e XY. B conserva le 123 firme di A, comprese le due segnalazioni ereditate sulle PTH UART rispetto al padre adottato. Al taglio compaiono anche due estremità libere che scompaiono alla riposa. [Verifica nativa](verify.py) · [Rapporto differenziale](evidenze/checks.json)

## Gruppi della sezione

Il replay riconcilia 476 gruppi fisici sulle 189 reti aperte del padre con le 287 aperture del DRC. Le 41 aperture di competenza o d'interfaccia sono classificate sotto. Il confronto integrale delle partizioni controlla anche i gruppi esterni. [Inventario per pad, UUID e XY](../gpio0-rx/parent-groups.json) · [Marker di sezione](../inventario.json)

| Gruppo | Aperture | Esito |
|---|---:|---|
| SPI CLK e CS0 locali | 0 | Verificati J3.31–U1.AE16 e J3.34–U1.AG17–R2103.1. Superati i requisiti geometrici sul corridoio completo. |
| Display | 0 | Verificata la continuità ereditata di reset e MOSI. |
| UART espansione | 2 | Verificati i lanci J3.25 e J3.26 fino a B.Cu. Bloccati i due terminali SoC. Sul combinato l'area PTH raggiungibile è zero presso U1.Y25 e U1.Y26. |
| Altra espansione | 6 | Bloccati GPIO2/3 e MISO/CS1 presso U1.K3/L2/AE18/AF15. ADDON_USB_DP/DM richiedono le uscite U1.AE27/AE26 e percorso differenziale riferito. Tutte le uscite sono fuori finestra. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e RESET_N richiedono U1.AE20/D26/1P12. Il secondo ramo RESET_N interessa U4.67 in POWER. |
| I²C lento | 4 | Due aperture lato U1. Sul combinato U10.B1/A3 hanno area PTH raggiungibile nulla. GND, WIFI_VBAT, WIFI_REG_ON e +3V3_PMU delimitano il percorso. I sei tracciati precedenti a U10 fisso risultano bloccati. |
| Quarzo | 6 | Due aperture richiedono U1, quattro un altro loop locale. Le due pose compatte esaminate stimano 13,05 e 12,40 pF rispetto al budget di 12 pF. Resta aperto il margine di avvio. |
| Ritorni GND | 10 | Sette aperture coinvolgono U1 e tre U8001. Le sfere sono esterne alla finestra. Verificato il ritorno locale In4 del clock. |
| Interfacce adiacenti | 9 | +3V3_IO (3), PMIC_SLEEP (2), PMIC_INT_N e THERMAL_SHUTDOWN richiedono POWER o U1. CHASSIS (2) interessa J2/Ethernet e l'isolamento. |

La prosecuzione sul combinato ha ripetuto gli screening U1/U10 e il controllo positivo del sito J3.25. Il registro limita la mobilità a un UUID e prescrive tutti i vertici. Gli interventi necessari alle aperture residue interessano altri oggetti o altre finestre. Il combinato e la revisione CAM della sezione MEMORY rimangono nella sua consegna separata. [Screening sul combinato](evidenze/checks.json) · [Prove precedenti per gruppo](../tx-spi-sda/README.md)

## Riproduzione

Dalla radice del repository con KiCad CLI/pcbnew 10.0.7 e Python 3, eseguire in una directory vuota. Il replay ricostruisce le librerie anche da checkout sparso. In un runtime isolato si possono impostare KICAD_CLI e KICAD_PYTHON sui wrapper locali e CAD_REPLAY_ROOT sul percorso della directory visto dal runtime.

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/clock-in3
bash "$kit/replay.sh" "$(mktemp -d)"
```

Il replay del 10 dicembre 2026, dalle 21:25:53 alle 21:26:46 UTC, ha richiesto 53 s (0,0147 h). Ha riprodotto byte per byte il PCB, l’inverso, le preimmagini, l’inventario, i rapporti e l’archivio CAM, SHA-256 `593907d09b175efb4349e46f410beac9cd65222de7b24cfb4c7a18c9ff147449`. Dal primo DRC alle 21:22:25 UTC al termine del replay sono trascorsi 261 s (0,0725 ore CAD di calendario, incluse preparazione dei controlli e verifiche). La consegna è locale sul feature.
