# SECTION-USB · margine fra U9 e +3V3_AON

**SOSPESO per la sezione completa.** J1.A6–U9.1 porta il padre da 287 a 286 aperture. Le due copie consegnano la stessa chiusura. La traslazione di U9 aggiunge 100 µm di distacco sia al land sia al tracciato D+ lato protezione. Saldo cumulativo sulla copia **+1 chiusura**, contributo della traslazione **0**, adottato **0**.

| Copia | SHA-256 del PCB | Aperture / reti | Isole | Firme DRC |
|---|---|---:|---:|---:|
| C1612+R1503 adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` | 287 / 189 | 572 | 121 |
| Taglio diagnostico CC2 sul retro | `a72241ab6f9c9a7aae82b414a30621fffe7fd4a653cffc608d9624beca27db3a` | 288 / 190 | 573 | 123 |
| [A · D+/CC2 isolato](isolated/phy-joint.kicad_pcb) | `6a8ba0e7563f63756c8c97bcc65e98087e9e7e5a9a52f43b2f5ff31d716828d7` | 286 / 189 | 571 | 121 |
| Taglio diagnostico dei raccordi frontali U9 | `62118b89bc8f91e28ff11e6dde4ed3926a89fba0711d25afa6a83aeb85b4d4be` | 292 / 191 | 577 | 126 |
| [B · combinato con U9 traslato](combined/phy-joint.kicad_pcb) | `b99245862512c2e25f7e32904253a050ab024dd3ceb3d263148818bb1a0b21d2` | 286 / 189 | 571 | 121 |
| Inverso B → A | `6a8ba0e7563f63756c8c97bcc65e98087e9e7e5a9a52f43b2f5ff31d716828d7` | 286 / 189 | 571 | 121 |

## Padre e mandato

Il registro operativo e il blob BACKLOG.md di `origin/hardware` a `60ba1ab08dd18f6b71e1f983949f1d7e20b118f2` hanno SHA-256 `5dee1804c45fd9263bd95414b8f9ddb6bdd39815f8382555bebcb3e04cfb5bba`. La riga in lavorazione ADAPT-6df398ebe731b9ff indica phoenix-server, feature/section-usb e la consegna 56fce2d5. Gli owner di SECTION-USB e zona-sezione-USB coincidono per titolare, worktree e padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. SHA-256 di ciascun owner `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il manifest e il PCB padre hanno gli stessi blob su HEAD e sul riferimento pubblicato.

Alle 00:12 UTC dell’11 dicembre il server disponeva di due CPU, 9.524 MiB di RAM disponibile e almeno 149 MiB di disco. Nessun processo CAD era visibile all’avvio. Il replay crea una directory privata e controlla i lock di editor e i descrittori di scrittura visibili sull’inode prima di ogni delta. Le altre due prenotazioni in lavorazione coprono U2.G9 a x31,75–34,60 y4,90–7,10 e U2.T9 a x29,10–32,75 y9,90–12,65 mm. La deroga USB copre la ricostruzione prescritta e la sola traslazione con i suoi raccordi entro x8,54–12,16 y15,56–18,67 mm. Il resto del bundle connettore, l’escape U1, i domini adiacenti e le regole del padre restano riservati.

## Modifiche sulla copia

Il controllo A ricostruisce le due PTH D+ e la riposa CC2 sul retro direttamente sul padre adottato. La geometria coincide con la prova isolata della revisione 32AAB6726A512AA8. Lo SHA del controllo coincide con quello della sua copia indipendente. La precedente consegna PG/TX2 e la sua revisione CAM rimangono separate. Nel taglio diagnostico iniziale J1.B5 perde U9.5 e U6.1. La riposa ripristina entrambe le relazioni e il nuovo ramo unisce J1.A6 a U9.1.

Per B il delta successivo accorcia il tratto CC2 `18a406cd-5106-4204-b6c7-cc123cdafc87` fino a (12,000; 18,400) mm e conserva sul posto la coda fino a (13,600; 18,400), anche durante il taglio diagnostico. Il giunto GND (12,000; 17,000), il nodo CC1 (10,000; 17,600), +3V3_AON, le forature e il percorso In2 mantengono le coordinate di A. La nuova ipotesi muove soltanto U9 `c4188fb7-2b63-4554-a766-22e842f4747a` da (11,000; 17,000) a (11,000; 17,100) mm su F.Cu, a −90°. I dieci segmenti nuovi sono larghi 0,200 mm. Il replay verifica la differenza di record del footprint, i pad, la courtyard e gli ingombri delle piste. Per la coda CC2 la differenza geometrica termina al nuovo innesto, calotta inclusa.

Prima di ogni taglio, posa e inversione l’inventario registra SHA sorgente, UUID, reti, XY e oggetti nella finestra. I due tagli diagnostici sono esclusi dai PCB consegnati. L’archivio conserva anche le partizioni complete e le differenze di record dirette e inverse. [Evidenza per stadio](evidence.zip)

Il taglio frontale ha prodotto sei aperture temporanee. Su CC1, J1.A5, U6.2 e U9.4 diventano tre isole. Su CC2 si separa U9.5 dal gruppo J1.B5–U6.1. D+ perde A6–U9.1. U9.3 e U9.8 si separano entrambi dal gruppo di massa. Il DRC aggiunge quattro avvisi di pista pendente e uno di via pendente alla PTH D+ (8,650; 16,050). B ripristina tutte le partizioni di A. Il ponte J1.A7–B7 resta continuo in ogni stadio. I due ritorni U9 raggiungono la PTH GND `d62fbb5c-90e0-4f82-9c16-943a0a3b7cd7` a (13,800; 17,750) e i piani In1/In4. Ognuno dei sei stadi supera 921 verifiche pregresse e i quattro controlli del selettore sull’overlay. Le firme DRC sono confrontate per tipo, severità, UUID e XY dopo refill e ricarica.

## Margini misurati sui file di fabbricazione

| Misura | Controllo A | Combinato B | Criterio per B |
|---|---:|---:|---:|
| +3V3_AON → intera pista D+ lato U9, calotte incluse | 0,200 mm | 0,300 mm | ≥0,290 mm |
| +3V3_AON → land U9.1 | 0,200 mm | 0,300 mm | ≥0,290 mm |
| CC2 → land U9.6 | 0,200 mm | 0,250 mm | ≥0,200 mm |
| D+ sull’asse J1.A6–U9.1, barilotti esclusi | 8,534678 mm | 8,534998 mm | ≤8,540 mm |
| Courtyard U9 → courtyard più vicina, U14 | 0,210 mm | 0,210 mm | Libera |

Il rail fisso imponeva 0,200 mm al land nella posa originaria anche modificando il solo tratto D+. Sul combinato entrambi i distacchi superano la soglia richiesta di 10 µm. In B la courtyard occupa x9,985–12,015 e y15,675–18,525 mm. Il confronto verifica l’intera larghezza delle nuove piste su In1. La proiezione D+ interseca 100.287,531 µm² nell’antipad terminale. Fuori da esso si misurano 0 µm² scoperti. Anche il giunto CC2 ha 0 µm² scoperti nella finestra. Sulla coda CC2 trattenuta esistono 49.928,558 µm² scoperti oltre la finestra, già presenti in A. La coda è interamente contenuta nel rame di A e il Gerber In1 è identico. Perdita aggiuntiva sotto le 5.117 piste fisse riferite a In1 e le 3.067 riferite a In4 pari a 0 µm².

Rispetto all’adottato il controllo introduce due fori PTH da 0,200 mm. I centri sono (8,970; 19,680) e (8,650; 16,050) mm. Le corone da 0,450 mm forniscono 125 µm di anello nominale, 100 µm se si applicano 25 µm di solo disassamento. Il minimo foro–land estraneo è 377,353 µm lato A6, la distanza minima corona–piano è 200,500 µm. Sul retro restano 235 µm fra corona A6 e CC2 e 220 µm fra CC2 e corona VBUS_RAW. Da A a B le due forature e i cinque Gerber B/In1/In2/In3/In4 sono identici dopo la normalizzazione delle date. Restano aperte la conferma CAM con registrazione, diametro e incisione di processo, la risposta ESD e la verifica di impedenza e simmetria della coppia completa. [Gerber ed Excellon dei tre stati](artwork.zip) · [Misure per stadio](summary.json)

## Aperture della sezione

Il conteggio per rete deriva dal DRC nativo. Per ogni isola l’inventario riporta i pad con UUID e XY e gli oggetti connessi che intersecano la finestra. Il conteggio delle aperture equivale al numero di isole meno uno su ciascuna rete. I due orientamenti della presa richiedono anche i rami che rimangono aperti. [Inventario e sonde sul Gerber di B](remaining.json)

| Gruppo | Aperture padre → B | Verifica o causa del blocco |
|---|---:|---|
| CC1/2, orientamento, comandi del mux, alimentazione e protezione VBUS, schermo | 0 → 0 su 22 reti | Tutte le partizioni conservate. CC1 collega J1.A5, U9.4 e U6.2. CC2 collega J1.B5, U9.5 e U6.1. |
| USB_DP e USB_DM | 5 → 4 | A6–U9.1 chiuso, A7–B7 continuo. B6–A6 attraversa il ponte D−. J1.A7 e il gruppo del ponte D− si trovano oltre la finestra del nuovo lancio U9.2. Le uscite U1.AF26/27 richiedono il fanout SoC. |
| USB_TX1_P/N | 4 → 4 | J1.A2/A3, U7.1/2 e C601/602.2 formano tre isole per polarità. I lanci J1 attraversano VBUS_RAW. Raggiungere le capacità richiede accesso a U7 fuori finestra. |
| USB_TX2_P/N | 4 → 4 | J1.B2/B3, U8.1/2 e C603/604.2 sono separati. Le due unioni del precedente combinato TX2 sono in revisione separata. Questo padre richiede accessi J1/U8 e U8/capacità oltre la finestra U9. |
| USB_RX1_P/N e USB_RX2_P/N | 8 → 8 | J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18 hanno tre gruppi ciascuna. I lanci appaiati richiedono le sedi esterne dei due clamp e del mux e un riferimento continuo. |
| MUX_TX1/2_P/N | 4 → 4 | I pad 1 di C601–C604 devono raggiungere U6.17/16/21/20. Gli arrivi U6 e le transizioni di coppia restano fuori finestra. |
| SOC_USB_TX/RX_P/N | 4 → 4 | U6.6/7/9/10 e le sfere U1.AD26/27 e AB26/27 richiedono il corridoio mux e l’escape U1. |
| SOC_VBUS_DET, USB_AVDD_0V9/1V8 | 3 → 3 | Verificati i gruppi del partitore e dei bypass locali. Restano esterni U1.1P14, 1L14 e 1M15 e le interfacce PWR. |
| ADDON_USB_DM/DP | 2 → 2 | J3.21/19 e U1.AE26/27 richiedono il corridoio IO e l’escape U1. |

Le interfacce condivise conservano tutte le partizioni del padre. +3V3_AON, +5V_MAIN e AON_READY sono continue. Su GND, +3V3_IO e RESET_N i gruppi USB locali sono continui con aperture remote. VDDA_0V9 presso R1601.1 e VCCA_1V8 presso C1635.1 mantengono le aperture verso U1. Le sonde rettilinee da 0,200 mm sono proiezioni diagnostiche su F.Cu. Sul combinato nessuna delle 23 reti aperte ha due isole con oggetti nella finestra. Si contano 31 aperture USB-C e due add-on. Le sonde A7–U9.2 e B6–A6 incontrano rispettivamente CC1 e il ponte DM. Le sonde U7.1/2–C601/602.2 incontrano CC1/2 e le proiezioni U8.1/2–C603/604.2 incontrano CC_OUT1_N. Una chiusura ulteriore richiede una finestra esterna. [Inventario delle interfacce del padre](../evidence.json)

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, eseguire il replay in una nuova directory privata.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u9-margine/replay.sh
```

Il secondo replay completo ha rigenerato entrambi i PCB, i due archivi, il riepilogo delle misure e l’inventario residuo byte per byte. L’inverso della sola traslazione restituisce il PCB A byte per byte. Il confronto include i file di progetto e regole che accompagnano ciascun PCB. Intervallo CAD osservato l’11 dicembre 2026 dalle 00:12:28 alle 00:23:17 UTC, **10 min 49 s (0,180 ore)**, inclusi i tagli diagnostici e la riproduzione. [Replay](replay.sh)
