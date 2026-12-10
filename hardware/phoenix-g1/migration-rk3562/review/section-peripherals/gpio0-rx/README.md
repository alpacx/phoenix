# SECTION-PERIPHERALS · riposa GPIO0 e accesso J3.26

**SOSPESO.** Sul coupon con dorsale, USB e GPIO0 riposato, J3.26 raggiunge la corona RX su B.Cu. U1.Y25 resta isolato. Il taglio e il ripristino di GPIO0 restituiscono le tre relazioni di U1.K2 con J3.27, U8101.2 e R8103.1. **Saldo netto su copia 0, adottato 0.** Entrambi restano a 287 aperture su 189 reti. [Combinato GPIO0](gpio/phy-joint.kicad_pcb) · [Coupon con RX](coupon/phy-joint.kicad_pcb)

## Autorizzazione, finestra e padre

Il 10 dicembre 2026 la riga operativa `ADAPT-8d6e7c0d9dc07ff7` assegnava SECTION-PERIPHERALS «In lavorazione» a phoenix-server. Il BACKLOG del worktree hardware e il blob a `origin/hardware@d15e7886f43e1615b0a74ac8a22737038c6e123c` avevano SHA-256 `cd84c4229fce7f6784627bb53621227f797c9f932367f5764991577ea36bb026`. Il feature partiva dalla consegna `1c6c8b30d679f909dcf116a107e517c7e2fb21e1`, discendente di `d58ae00d82fba4075fb081b37c9e76901c53d155`. I PCB adottati estratti dai due commit e dal riferimento pubblicato avevano lo stesso hash.

Prima del taglio, i lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS riportavano phoenix-server, subentro UART e IO locale a `8e9818248818`. Gli altri sei lock di sezione appartenevano al server e le sei sezioni risultavano sospese. La coda indicava questo feature come esecutore. Il worktree storico IO di codex-root e quello del lock zona-U1-escape erano assenti. Nel namespace visibile non risultavano editor o altri worker CAD. I due lotti attivi U2.G9 e U2.T9 terminavano rispettivamente a x34,60 e x32,75 mm, disgiunti dall'intero intervento e dai suoi antipad. Il rilievo iniziale dava KiCad CLI/pcbnew 10.0.7 ARM64, 2 CPU, 9,3 GiB RAM disponibili e 3,5 GiB liberi sul volume di lavoro.

La prova precedente valutava 59 centri RX mantenendo fisso GPIO0. Qui la PTH resta a (68,500; 2,835) mm e cambiano i sei segmenti di EXP_GPIO0 su In2, fra (68,200; 2,350) e (68,550; 2,200) mm. Il delta usa quattro tratti da 0,200 mm attraverso (68,410; 2,217), (68,465; 2,170) e (68,520; 2,170). I bounding box del rame rimosso e aggiunto stanno in x68,09–68,66 e y2,06–2,46 mm. La PTH GPIO0 è `40b10549-304f-40ad-ad22-2c13ee8bac30` a (68,900; 2,050), la SDA è `00edbe7f-65b6-4148-9c17-0270f35313bc` a (68,075; 1,795). Prima di ogni delta sono stati salvati SHA d'ingresso, pad, reti, UUID, XY, larghezze e forature. Il confronto integrale dei record verifica piazzamento, fori meccanici, contorno, definizioni delle zone, regole, dorsale e altri oggetti fissi. In1/In4 ricevono soltanto il refill. [Preimmagini](preimages.json) · [Delta e UUID](pose.py) · [Prova precedente](../j3-rx/README.md)

## Taglio e ripristino su copie ricaricate

| Stadio | Gruppi di pad | Aperture / reti | Firme DRC | Differenza dal controllo pertinente |
|---|---:|---:|---:|---|
| Padre adottato | 899 | 287 / 189 | 121 | Base del DRC per UUID e XY |
| Combinato dorsale + USB in ingresso | 900 | 287 / 189 | 121 | Stesse partizioni del padre con selettore ricostruito separatamente |
| Taglio dei sei segmenti | 901 | 288 / 190 | 122 | U1.K2 separato dagli altri tre pad GPIO0, un `track_dangling` in più |
| Combinato GPIO0 riposato | 900 | 287 / 189 | 121 | Tre relazioni ripristinate attraverso la PTH esistente, tutte le partizioni originali |
| Coupon con lancio RX | 900 | 287 / 189 | 122 | Unica firma aggiunta `via_dangling`, PTH RX `8a0b447f-b1b3-5eb8-9bc9-059be9238039` a (68,500; 2,835) |
| Rollback inverso dal coupon | 900 | 287 / 189 | 121 | Riproduce il combinato d'ingresso byte per byte |

Le 921 coppie pregresse e i quattro controlli USB passano anche al taglio. La perdita di una unione GPIO0 emerge dal DRC e dalle partizioni complete. I dieci pad +5V_ADDON, C8102.1, U8101.5 e J3.1–8, restano collegati in tutti gli stadi. Il replay controlla tipo, severità, UUID e XY delle firme, conteggio per rete e insieme degli oggetti rimossi e aggiunti. L'inventario sul padre riconcilia 476 gruppi fisici sulle 189 reti aperte con le 287 aperture del DRC. [Partizioni del padre con pad, UUID e XY](parent-groups.json) · [Differenziale e hash per stadio](verification-gpio.json)

| Artefatto | SHA-256 |
|---|---|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| Combinato d'ingresso e rollback | `281f02ba855cde6b769732fb06191b5135511cec1d877bea4a308b6079174ac7` |
| Combinato GPIO0 riposato | `2e13baa3d343a0254e9ae9b2faee3c26ccad9a354084d5b6577fb3b487a4d5fe` |
| Coupon GPIO0 + RX | `63b343afc55f80270e900ab4c100419e4ee8755ba7cdb3b8d93fc25b060f6e07` |

## CAM e ritorni

| Misura nominale da Gerber / Excellon | µm | Margine, µm |
|---|---:|---:|
| Nuovo tratto GPIO0 – corona SDA su In2 | 210,756 | 10,756 sopra 200 |
| Nuovo tratto GPIO0 – corona RX su In2 | 245,285 | 45,285 sopra 200 |
| Corona RX – GPIO0 preesistente adiacente su In2 | 233,323 | 33,323 sopra 200 |
| Corona RX – dorsale +5V_ADDON su In3 | 214,408 | 14,408 sopra 200 |
| Corona RX – rame GND su In1 e In4 | 200,500 | 0,500 sopra 200 |
| Foro RX – land estraneo più vicino, corona GPIO0 | 481,036 | 231,036 sopra 250 |
| Foro RX – rame estraneo più vicino, incluso il piano | 325,500 | 75,500 sopra 250 |

La PTH RX è Ø0,450/0,200 mm sui sei strati e introduce un solo colpo Excellon metallizzato. L'anello nominale è 125 µm. Con disassamento radiale ipotetico di 25 µm restano 100 µm prima del contributo di utensile e incisione. Il lancio su F.Cu è largo 0,200 mm e lungo 1,020 mm. I margini misurati sono CAD nominali. Tolleranze di processo e comportamento del ritorno elettrico restano da qualificare. [Misure dei sei strati](cam-gpio.json) · [Gerber e forature delle due copie](cam-plots.zip)

**Effetto della sola riposa.** I piani hanno XOR nullo rispetto all'ingresso. Cambia la posizione della pista rispetto ai vuoti esistenti. Sull'unione di tutto il rame di EXP_GPIO0 su In2, contando una sola volta le sovrapposizioni ai giunti, l'area senza In1 passa da 446.016,513 a 452.086,071 µm², **+6.069,558 µm²**. Per controllare anche un eventuale percorso diverso fra i waypoint, l'unione del rame fisso e dei soli dischi inscritti di raggio 100 µm nei punti obbligati lascia già scoperti almeno 451.743,441 µm². La sola interpolazione fra quei punti non può riportare la copertura al valore iniziale.

**Effetto dell'aggiunta RX sulla stessa posa GPIO0.** La differenza fra i piani riempiti, intersecata con l'intera larghezza delle 8.197 piste preesistenti sul loro piano di controllo, dà **0 µm² di perdita aggiuntiva**. La superficie senza In1 sull'intera GPIO0 resta 452.086,071 µm². Il solo lancio RX ha un vuoto terminale di 100.299,500 µm², contenuto entro 450 µm dal centro della PTH. L'XOR dei piani fuori dalla finestra RX storica x66,70–70,10 e y2,40–4,30 è 2.989,950 µm² su ciascun piano. Il valore coincide con il coupon storico. Lo script controlla F.Cu/In2 su In1 e In3/B.Cu su In4, e proietta anche le piste residenti sui piani sul piano opposto. [Aree per strato e UUID](verification-gpio.json)

## Classificazione della sezione

| Gruppo | Aperture del padre | Esito |
|---|---:|---|
| Display | 0 | Verificato in continuità, inclusi LCD_RESET e MOSI. Timing e prestazioni elettriche da qualificare. |
| UART espansione | 2 | Accesso RX locale verificato. U1.Y25 e U1.Y26 bloccati, zero siti PTH nominali nella ricerca a 25 µm sul coupon. J3.25 bloccato, zero lanci rettilinei su 317.101 centri a passo 5 µm con proiezione nominale contenuta nella finestra J3. Il precedente centro TX a y0,495 interferisce con SPI_CS0_N e supera il confine. |
| Altra espansione | 6 | GPIO2/3 e SPI MISO/CS1 richiedono escape U1 fuori delega. ADDON_USB_DP/DM richiedono accesso congiunto ai pad SoC, coppia differenziale e riferimento. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e un gruppo RESET_N bloccati lato U1. Il secondo gruppo RESET_N arriva a U4/POWER. |
| I²C lento | 4 | Due aperture lato U1. Sul coupon U10.B1 e U10.A3 danno zero siti PTH nominali. Le sei dorsali storiche a U10 fisso risultano bloccate e gli accessi dai passivi convergono su (70,000; 27,725) mm. |
| Quarzo | 6 | Due aperture lato U1. Quattro locali bloccate dalla mancanza di una posa compatta con carico parassita e margine di avvio verificati. |
| Ritorni GND | 10 | Sette aperture coinvolgono U1, tre U8001. Il rilievo del riferimento locale di GPIO0 è riportato separatamente sopra. |
| Interfacce adiacenti | 9 | +3V3_IO, PMIC_SLEEP, PMIC_INT_N e THERMAL_SHUTDOWN coinvolgono POWER/U1. CHASSIS coinvolge J2/Ethernet. |

La ricerca ai pad U1/U10 usa il modello di sezione a rame fisso, pista da 0,200 mm e PTH da 0,450/0,200 mm. Su RX la portata da U1.Y25 è 0,410 mm. Il punto diagnostico storico (50,650; 23,425) interessa il ritorno GND F.Cu `3217745d-1d41-4f42-96e6-11d27c9c3bda`; la sua finestra di ripristino oltrepassa quella disponibile. La nuova verifica TX esplora anche la posa dal lato opposto del connettore a rame fisso. I risultati si riferiscono alle geometrie e alle griglie provate. [Screening lato SoC e I²C](other-terminals.json) · [Screening TX da J3.25](tx-window.json) · [Inventario di sezione e marker](../inventario.json) · [Ostacoli e UUID](../uart/server-solo-a.md)

SECTION-MEMORY risultava **Sospeso** alla consegna `b01aa057`. Il suo replay storico di F3 isolato senza via U3 riporta 286 aperture, foro–pad U2.G3 di 265,389 µm e margine di 15,389 µm sopra 250. Il combinato storico F3+U3 in revisione CAM riporta 285 aperture. Sono risultati della consegna MEMORY, separati dal saldo PERIPHERALS.

## Riproduzione

Dalla radice del feature con KiCad CLI/pcbnew 10.0.7, Python 3 e Git, eseguire in una directory vuota.

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-rx
bash "$kit/replay.sh" "$(mktemp -d)"
```

Per un runtime isolato, impostare `KICAD_CLI` e `KICAD_PYTHON` ai wrapper locali e `CAD_REPLAY_ROOT` al percorso del replay visto da KiCad. Il replay confronta i due PCB, il rollback, gli inventari, le misure e l'archivio CAM. Le sole date di esportazione vengono tolte dai Gerber e dal file di foratura per rendere il confronto ripetibile.

Il replay finale del 10 dicembre 2026, dalle 19:05:04 alle 19:06:31 UTC, ha richiesto 87 s (0,024 h di CAD automatizzato e controlli). Ha riprodotto byte per byte i due PCB, il rollback, i sei rapporti JSON e i 14 file CAM con date normalizzate. Dal primo DRC alle 18:57:13 UTC al termine del replay sono trascorse 0,155 h, incluse analisi e preparazione delle evidenze.
