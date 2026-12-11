# SECTION-USB · J1.A6–U9.1 su In2

**SOSPESO per la sezione completa.** Il combinato privato verifica la riposa D+ fra le due PTH esistenti. Il delta di questo lotto ripristina una connessione interrotta per la prova e aggiunge zero chiusure rispetto al combinato U9. Il candidato cumulativo chiude J1.A6–U9.1 rispetto al padre adottato. Saldo adottato zero. [PCB](combined/phy-joint.kicad_pcb) · [Misure e hash](summary.json)

## Mandato e perimetro

L’11 dicembre 2026 la riga ADAPT-c7dc9bd3c292a82d di SECTION-USB era *In lavorazione* per phoenix-server, feature/section-usb. Il registro operativo coincideva byte per byte con quello di origin/hardware a `4c71fc55b9bfdaa579d1ceb03b00579756f2a5d0`, SHA-256 `d5127e2f25ff4a94f9c04e608a7f6fd05efb386009ebd101dae767da9b87e1a5`. La coda nominava un solo esecutore. I due owner SECTION-USB e zona-sezione-USB riportavano quel titolare, questo worktree e il padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Ciascun owner aveva SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612+R1503 aveva SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. I blob del manifest e del PCB adottato coincidevano sul padre di prenotazione, su HEAD e sul riferimento pubblicato.

La finestra concessa copre x 8,54–10,50 e y 15,94–19,79 mm, per i soli cinque segmenti D+ In2 e la loro sostituzione. L’intero ingombro di ogni segmento rimosso o aggiunto ricade nella finestra. Il lock storico USB copre il lato connettore. La nota concede questa operazione con J1, U9, i lanci esterni, le PTH e le altre reti fissi. Le due riserve terze in lavorazione iniziano a x 31,75 mm per U2.G9 e x 29,10 mm per U2.T9. Le finestre relative a STACK, escape U1, rail, add-on e connettore restano assegnate ai rispettivi titolari. Lo studio precedente traslava U9 di 100 µm mantenendo i cinque segmenti originali. Le revisioni CAM dei combinati USB e MEMORY restano separate. [Prova di partenza](../u9-margine/README.md)

All’avvio erano disponibili due CPU, 9,3 GiB di RAM e 59 MiB sul filesystem del worktree. Il replay usa una directory privata nuova sotto /tmp con tmpfs limitato a 512 MiB. Il controllo dei processi visibili non rilevava altri esecutori CAD. Prima del taglio, della riposa e dell’inverso il replay controlla i lock di editor e i descrittori di scrittura visibili sull’inode sorgente. Registra UUID, reti, XY, ingombri, SHA e geometria prevista prima di ogni delta, poi confronta i record dell’intera scheda. [Inventari pre-delta, partizioni, firme e delta per UUID](evidence.zip)

## Taglio e ripristino

La pista da 0,200 mm parte dalla PTH a (8,970; 19,680) mm. Attraversa (9,630; 19,460), (10,100; 19,070), (10,390; 18,520), (10,390; 17,940), (9,990; 17,010), (9,900; 16,700) e (9,640; 16,360), e raggiunge la PTH a (8,650; 16,050). Le PTH conservano land da 0,450 mm e fori da 0,200 mm. I prefissi UUID rimossi in ordine di percorso sono `679b8819`, `da7e0bca`, `d8bb2c8b`, `3878e7b2` e `d429b581`. Il replay verifica tutti gli UUID completi e gli estremi contro il combinato U9.

| Stadio dopo refill e ricarica | Aperture / reti | Isole di pad | Firme DRC | Esito |
|---|---:|---:|---:|---|
| C1612+R1503 adottato | 287 / 189 | 572 | 121 | A6 e U9.1 separati |
| A · combinato U9 | 286 / 189 | 571 | 121 | A6 e U9.1 connessi |
| Taglio dei cinque segmenti In2 | 287 / 189 | 572 | 123 | Si perde soltanto A6–U9.1. Le due PTH D+ generano ciascuna un avviso temporaneo |
| B · riposa In2 | 286 / 189 | 571 | 121 | Ripristinate tutte le partizioni di A |
| Inverso B → A | 286 / 189 | 571 | 121 | Ripristinati i cinque record e lo SHA di A |

Il confronto usa ogni isola di pad per UUID e ogni firma per tipo, severità, UUID e XY. Le partizioni del taglio coincidono con quelle del padre adottato. Ogni stadio supera le 921 coppie pregresse e i quattro controlli del selettore sull’overlay. I ritorni U9.3/8 raggiungono la PTH GND a (13,800; 17,750) e i piani In1/In4. Il ponte J1.A7–B7, J1.A5–U9.4–U6.2 e J1.B5–U9.5–U6.1 restano continui anche durante il taglio.

## Lunghezze, rame e foratura

| Misura nominale | A | B | Limite per B |
|---|---:|---:|---:|
| Asse D+ su In2 | 5,538427 mm | 5,308803 mm | ≤ 5,310 mm |
| Asse J1.A6–U9.1, barilotti esclusi | 8,534998 mm | 8,305374 mm | ≤ 8,310 mm |
| Pista In2 → corona USB_CC1 a (9,300; 17,000) | 276,041 µm | 333,850 µm | ≥ 330 µm |
| Pista In2 → corona GND a (9,300; 20,300) | 295,000 µm | 367,539 µm | ≥ 360 µm |
| Pista In2 → dorsale VBUS_RAW da 1,500 mm | 400,000 µm | 437,766 µm | ≥ 430 µm |
| +3V3_AON → pista D+ / land U9.1 sul fronte | 300 / 300 µm | 300 / 300 µm | 300 / 300 µm |

Questi minimi comprendono gli otto tratti e le rispettive calotte. La corona CC1 è anche il rame estraneo più vicino sull’intero Gerber In2. Il distacco minimo della nuova pista da fori estranei è 458,850 µm, verso la PTH CC1. La corda diretta e il percorso al gomito ovest attraversano VBUS_RAW. Il gomito est a (10,390; 18,520) interseca CC1 e lascia solo 20,309 µm dalla dorsale. Le tre alternative sono sonde geometriche sui Gerber con i medesimi estremi e larghezza. La sola posa applicata nella finestra è quella a otto segmenti. [Gerber e forature A/B con date normalizzate](artwork.zip)

Il confronto con A riproduce cinque Gerber e i due Excellon identici byte per byte dopo normalizzazione delle date. Sul percorso B la superficie priva di riferimento In1 è 200.564,940 µm² dentro i due antipad terminali e 0 µm² fuori. In1 e In4 perdono 0 µm² sotto le rispettive 5.123 e 3.067 piste fisse. Il controllo usa il poligono di tutta la pista e i due antipad individuali ricavati dal refill di calibrazione. L’anello nominale delle PTH resta 125 µm, 100 µm con 25 µm di solo disassamento. Le tolleranze CAM combinate, l’impedenza, la simmetria con D− e la risposta ESD richiedono qualifica separata.

| PCB | SHA-256 |
|---|---|
| Padre adottato C1612+R1503 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A / rollback | `b99245862512c2e25f7e32904253a050ab024dd3ceb3d263148818bb1a0b21d2` |
| B consegnato | `47de204f5e6ca6e6c11c8bb92ddea3fd2e7c18edb9c5cf764a73bf07e5844bcb` |

## Gruppi del DRC

Il padre presenta 32 aperture USB-C e due add-on su 23 reti dedicate. B presenta 31 aperture USB-C e due add-on. L’inventario comprende anche le 22 reti dedicate già continue. Il confronto integrale delle partizioni comprende i rail condivisi e le masse. [Inventario e sonde sul combinato](interfaces.json) · [Inventario delle interfacce del padre](../evidence.json)

| Gruppo | Aperture padre → B | Verifica o causa del blocco residuo |
|---|---:|---|
| CC1/2, orientamento, comandi mux e corrente, protezioni, VBUS e schermo | 0 → 0 | Verificate tutte le 22 reti. I 13 pad di VBUS_RAW e i 15 di VBUS_PROTECTED rimangono nei rispettivi gruppi. |
| USB_DP e USB_DM | 5 → 4 | Verificati A6–U9.1 e A7–B7. La proiezione B6–A6 attraversa il ponte D− e B7–U9.2 incontra VBUS_RAW. Gli accessi B6, U9.2 e al ponte D− richiedono altro rame e altre sedi. Il ramo remoto termina sulle sfere isolate U1.AF26/27. |
| TX1 lato J1 e capacità | 4 → 4 | J1.A2/A3, U7.1/2 e C601/602.2 formano tre isole per polarità. I lanci incontrano VBUS_RAW. Le proiezioni dal clamp alle capacità incontrano CC1/2. |
| TX2 lato J1 e capacità | 4 → 4 | J1.B2/B3, U8.1/2 e C603/604.2 sono separati. La posa posteriore di U8 appartiene a un altro combinato, in revisione CAM. Le proiezioni U8.1/2–C603/604.2 incontrano CC_OUT1_N. |
| RX1 e RX2 | 8 → 8 | J1.B11/B10–U7.4/5–U6.15/14 e J1.A11/A10–U8.4/5–U6.19/18 richiedono accesso a entrambe le polarità, ai clamp e al mux oltre la finestra. Le sonde J1.B11–U7.4 e J1.A11–U8.4 incontrano rispettivamente VBUS_RAW e +3V3_AON. |
| MUX_TX1/2_P/N | 4 → 4 | U6.16/17/20/21 e i pad 1 di C602/601/604/603 richiedono il corridoio mux e transizioni della coppia coordinate con STACK. |
| SOC_USB_TX/RX_P/N | 4 → 4 | U6.6/7/9/10 e U1.AD26/27, AB26/27 richiedono il corridoio mux e l’escape SoC. |
| SOC_VBUS_DET e USB_AVDD_0V9/1V8 | 3 → 3 | Verificati partitore e bypass locali. Restano le sfere isolate U1.1P14, 1L14, 1M15 e le interfacce di alimentazione. |
| ADDON_USB_DP/DM | 2 → 2 | J3.19/21 e U1.AE27/26 richiedono i corridoi IO ed escape U1. |

Contando anche i rettangoli di ingombro che toccano la finestra da fuori, tra le reti aperte entrano solo tre isole, ciascuna su una rete diversa. Sono U9.2 su D−, J1.A6/U9.1 su D+ e C602.2 su TX1_N. Per ognuna manca una seconda isola raggiungibile. Le restanti 20 reti aperte hanno zero isole nella finestra.

Sui domini condivisi +3V3_AON, +5V_MAIN e AON_READY sono continui. Le aperture remote di GND, +3V3_IO e RESET_N conservano i gruppi locali USB. VDDA_0V9 presso R1601.1 e VCCA_1V8 presso C1635.1 conservano le aperture verso U1.

## Riproduzione

Dalla radice del worktree eseguire il replay con il runtime server KiCad 10.0.7 ARM64. Il comando estrae il padre in una directory privata e confronta PCB, progetto, regole, librerie, misure e archivi con la consegna. Per conservare una seconda copia degli output, passare il percorso di una nuova directory come unico argomento.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/dp-in2/replay.sh
```

Due esecuzioni complete da directory private nuove hanno riprodotto byte per byte il PCB B con progetto e regole, i due JSON e gli archivi di delta e artwork. Il rollback da B ha riprodotto lo SHA di A in entrambe. Il primo avvio preparatorio aveva completato le misure ma si era interrotto nella fase di confezionamento. Intervallo CAD osservato dal primo avvio alla verifica conclusiva l’11 dicembre 2026, 00:38:03–00:43:23 UTC, **5 min 20 s (0,089 h)** inclusi il taglio diagnostico e la riproduzione.
