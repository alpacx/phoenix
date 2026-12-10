# SECTION-USB · TX2 lato protezione U8

**SOSPESO per la sezione completa.** Il combinato privato chiude U8.1–C603.2 su USB_TX2_P e U8.2–C604.2 su USB_TX2_N. Le aperture scendono da 287 a 285 su 189 reti. Il saldo adottato resta 287, con zero chiusure adottate. I file P e N sono sottoinsiemi indipendenti dello stesso combinato e condividono la riposa GND di U8.3. [Misure per stadio](summary.json) · [Inventari pre-delta, partizioni dei pad e firme DRC](evidence.zip) · [Sei Gerber e due Excellon per variante](artwork.zip)

## Padre e perimetro

La nota operativa **ADAPT-4386aa540253c87c** riapre TX2 su U8. La prenotazione SECTION-USB e il lock zona-sezione-USB riportavano phoenix-server, il worktree feature/section-usb e il padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. I due file owner avevano SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il registro operativo coincideva byte per byte con origin/hardware a `286490e50a33a5930bf9334174d1524f840acadf`, SHA-256 del BACKLOG `1056d2743aad722afd7d7dee639e169de389c6f5da9d4f8f58905ff7ac92ea04`. La coda indicava SECTION-USB come unico esecutore server. Al controllo iniziale erano disponibili due CPU, 8,7 GiB di RAM e 1,1 GiB su disco.

Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato, verificato sul padre di prenotazione e su origin/hardware, ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il padre di **tutti e tre i candidati** è il combinato privato di `288c9431d5270cd740e84e2abfc3b3111c5060c2`, SHA-256 **`926145936646a8ee19321f922ecf35740e6cbf5568b07b78d2e5fe7fa40c2fd2`**. La precedente riposa su U7 e la giunzione CC2 lasciavano aperti entrambi i collegamenti di U8. F3 e la revisione CAM K3 appartengono alla prenotazione MEMORY.

Il delta interessa le impronte originali B.Cu di C603 e C604 e la finestra x 8,25–12,25 × y 26,29–28,45 mm. Le riserve terze in lavorazione U2.G9 e U2.T9 sono esterne anche in proiezione. Sono rimasti fissi J1, U6, il tronco VBUS, la seconda PTH GND incontrata, l’escape U1 e le interfacce PWR, STACK e IO. In1 e In4 ricevono il refill ordinario. La verifica iniziale non rilevava altri processi CAD visibili. Prima di ogni delta il replay controlla i lock KiCad e i descrittori di scrittura visibili del file sorgente e registra UUID, XY, reti e oggetti nelle tre finestre dentro una nuova directory privata con permessi 0700. Confronta per UUID tutti i record di rame e impronta, le definizioni delle zone, le regole e il contorno.

## Prove nell’ordine della riapertura

1. **Taglio di controllo.** Togliendo la PTH GND `5280365d-6213-4488-9480-bce1f95cb2b1` da (9,800; 27,200) e i suoi quattro segmenti frontali si isola soltanto U8.3. U8.8 mantiene il proprio percorso. La partizione passa da 573 a 574 isole e il DRC da 287 a 288 aperture. Le 921 coppie storiche e i quattro controlli USB passano anche sul taglio. La verifica specifica per pad rileva la perdita.
2. **PTH GND nella sede prescritta.** A (11,450; 27,140) la lunghezza di ritorno è 0,990833 mm e le isole tornano a 573. La corona dista però solo 0,075 mm dal tronco VBUS_PROTECTED su In2, UUID `bbe209f3-bc9c-4325-b4c8-50f0de1953d4`. Il DRC riporta una nuova firma di clearance, 124 complessive.
3. **Ripristino GND valido.** La stessa PTH Ø0,450/0,200 mm a (11,270; 27,140) lascia 0,255 mm verso il tronco. La pista F.Cu da 0,200 mm passa dal pad (11,000; 26,400) per (11,000; 26,800) e (11,270; 27,070). Il percorso U8.3–centro foro è 0,851838 mm. U8.8 arriva alla PTH originale `693c6fad-3cf2-49e0-8879-e65612ed276b` a (11,200; 24,800) in 0,882843 mm. I rami non condividono segmenti. Entrambe le corone hanno copertura piena in GND su In1 e In4. Tutti i gruppi di pad e tutte le 123 firme del padre privato sono ripristinati.
4. **C603 nella sede prescritta.** A (9,220; 27,950), orientamento 0°, il pad 1 MUX_TX2_P si sovrappone di 0,065 mm alla corona GND fissa `d9a619a6-165a-4b7d-b0bf-c1019d8181ff` a (8,300; 28,000). Dal foro al pad restano 0,060 mm. La coppia U8.1–C603.2 risulta continua, ma compaiono tre errori per corto, foro–rame e ponte di maschera. Lo stadio viene scartato.
5. **Rami consegnati.** C603 passa da (7,500; 22,000), 180°, a (9,110; 27,430), 90°. C604 passa da (12,500; 20,000) a (11,280; 27,950), mantenendo 180°. La PTH GND fissa presso C603.1 conserva il proprio rame. Entrambi i pad 1 rimangono sulle rispettive reti MUX_TX2. Le due piste F.Cu seguono gli assi dei pad U8 fino a y 26,800 mm, poi raggiungono le PTH prescritte. Su B.Cu ciascun ramo arriva direttamente al centro del proprio pad 2.

Il controllo completo alle **coordinate esatte della nota**, con entrambe le polarità, raggiunge anch’esso 285 aperture topologiche e 571 isole, ma registra 127 firme. I quattro errori sono il contatto fra C603.1 e la PTH GND fissa, il distacco foro–pad insufficiente, il ponte di maschera e la clearance verso VBUS_PROTECTED. Il replay conserva questo controllo come `nominal-pn` nell’archivio delle prove.

I quattro segmenti originali rimossi da U8.3 sono `c444360c-6149-4ea7-bc9c-cae22bb2a000`, `75ddf849-1ba1-4ef4-9884-3875cf5faa04`, `12200c21-c905-4040-9331-94b6dadbdfa8` e `c443cda7-dbd1-4cab-80d0-9fd8e5afa39f`. I file before.json nell’archivio riportano estremi, larghezze e UUID dei sostituti e delle impronte. Il replay assegna UUID deterministici ai nuovi oggetti. [Delta CAD](tx2.py)

## Risultati dopo refill e reload

| PCB candidato | Collegamento nuovo | Aperture / reti | Isole | SHA-256 |
|---|---|---:|---:|---|
| [P](p/phy-joint.kicad_pcb) | U8.1–C603.2 | 286 / 189 | 572 | `67dc9ec9a9416abd564477ff5fc615fdfa16936ce7b53ddd394b7e81b55357a9` |
| [N](n/phy-joint.kicad_pcb) | U8.2–C604.2 | 286 / 189 | 572 | `0dba14c123d93ac5c7bc985a27938dcec090bcc413e5e5a723833ef0856e44f6` |
| [Combinato P+N](combined/phy-joint.kicad_pcb) | Entrambi | 285 / 189 | 571 | `8bee1b2e50e12986f9678ee65ca28a1f42a1c22054dcae77cd5a4647b3b30424` |

Ogni candidato ripristina GND su U8.3, conserva il ritorno locale di U8.8 e supera le 921 coppie pregresse e i quattro controlli USB. Il confronto delle partizioni rileva solo le unioni di pad elencate. Le 123 firme coincidono con il padre privato per tipo, severità, UUID e XY. Rispetto alle 121 dell’adottato, le due firme aggiuntive sono i via_dangling preesistenti di U6.16 e U6.17. Nel combinato restano separati J1.B2 da U8.1, J1.B3 da U8.2, U6.21 da C603.1 e U6.20 da C604.1.

| Misura nominale sul combinato | P | N |
|---|---:|---:|
| Centro PTH segnale Ø0,450/0,200 mm | (9,910; 27,150) | (10,590; 27,150) |
| Centro pad 2 B.Cu | (9,110; 26,950) | (10,800; 27,950) |
| Lunghezza F.Cu + B.Cu, escluso il barilotto | 1,586007 mm | 1,588490 mm |
| Distacco minimo corona–piano su In1/In4 | 0,200500 mm | 0,200499 mm |
| Courtyard più vicino sul retro | 0,750 mm da C1202 | 0,810 mm da C603 |

Lo scarto di lunghezza è 0,002482 mm, entro 0,020 mm. La distanza fra le corone dei segnali è 0,230 mm. Il minimo rame–rame del delta sui sei Gerber è 0,200 mm fra il lancio N e il pad GND U8.3. Il minimo foro–land estraneo è 0,355 mm. Le corone hanno anello nominale di 0,125 mm. L’Excellon PTH registra il solo trasferimento GND e i due nuovi colpi di segnale. La sequenza NPTH è identica.

L’intersezione a larghezza intera con i piani plottati dà 0 µm² scoperti fuori dall’antipad proprio su ogni nuova pista. Il confronto prima/dopo dà 0 µm² di riferimento aggiuntivo perso sotto 5.116 piste fisse riferite a In1 e 3.074 riferite a In4. Sul retro i percorsi divergono verso i rispettivi condensatori. Lo scarto geometrico e la continuità galvanica sono verificati in CAD. Impedenza differenziale, conversione di modo, risposta ESD e margini dopo tolleranze di produzione richiedono qualifica.

## Gruppi della sezione

Il padre contiene 32 aperture dedicate e due add-on su 23 reti. Dopo il combinato rimangono 30 dedicate e due add-on. L’inventario riporta i pad di ciascuna isola, gli UUID, le coordinate e l’intersezione con la finestra. Per ognuna delle 23 reti, in questa finestra il combinato tocca al più una delle isole residue. Le sedi di origine autorizzano il solo trasferimento dei due condensatori. [Inventario e cause geometriche pregresse](../README.md#classificazione-delle-aperture) · [Partizioni aggiornate](evidence.zip)

| Gruppo | Aperture padre → combinato | Classificazione |
|---|---:|---|
| TX2 lato protezione e J1 | 4 → 2 | Verificati U8.1–C603.2 e U8.2–C604.2. Bloccati i due proseguimenti a J1.B2/B3, esterni alla finestra U8. |
| TX1, RX1 e RX2 lato connettore | 12 → 12 | Bloccati. Per RX2 sono presenti solo U8.4 e U8.5, ciascuno su un’isola distinta della propria rete. J1 e U6 sono esterni. TX1 e RX1 ricadono nel corridoio J1/U7 riservato. |
| Lato mux dei quattro condensatori TX | 4 → 4 | Bloccati. C603.1 e C604.1 raggiungono il perimetro sulle rispettive reti. Gli estremi U6.20/21 e tutti i terminali TX1 lato mux sono esterni. |
| USB2 J1–U9 | 3 → 3 | Bloccati. Ponte DM J1.A7/B7, pad DP A6/B6 e protezione U9 nel corridoio J1/U9 riservato. |
| USB2 e SS lato U1 | 6 → 6 | Bloccati. U9.1/2 e U6.6/7/9/10 richiedono l’accesso ad AF27/26, AD26/27 e AB26/27 nell’escape U1. |
| VBUS detect e bypass analogici | 3 → 3 | Verificati il partitore e i gruppi locali di bypass. Bloccati gli accessi a U1.1P14, 1L14 e 1M15. Le sorgenti analogiche condivise dipendono da PWR e dall’escape U1. |
| Add-on USB | 2 → 2 | Bloccati J3.19/21–U1.AE27/26, nelle interfacce IO e U1. |
| CC1/2, selettore, orientamento, alimentazioni, protezioni e masse locali | 0 dedicate | Verificate le partizioni del padre, compresi VBUS_RAW, VBUS_PROTECTED, USB_SHIELD e i ritorni U7/U8/U9. Le aperture remote sui rail e sulle masse sono attribuite alle sezioni adiacenti. |

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, eseguire il comando seguente. Estrae il padre di prenotazione e il combinato di ingresso da commit fissati, usa le librerie del progetto e confronta PCB, inventari e artwork con la consegna locale. La normalizzazione dell’artwork rimuove le sole righe di data. [Verifiche di connettività e fabbricazione](verify_tx2.py)

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/u8-tx2/replay.sh
```

La rimozione selettiva del delta P dal combinato, compreso il ritorno di C603 alla sede originaria, riproduce byte per byte il PCB N. La rimozione del delta N riproduce il PCB P. In ciascun taglio rimane continua la polarità opposta. L’inverso completo ripristina le due posizioni iniziali, il ramo GND originario di U8.3, le 573 isole e lo SHA-256 del padre privato.

Due estrazioni indipendenti hanno riprodotto i tre PCB, il controllo nominale, gli inversi e gli stessi file summary.json, artwork.zip ed evidence.zip. Tempo CAD trascorso il 10 dicembre 2026 dalla prima copia alla fine dell’ultimo audit **0,2411 h** (22:24:15–22:38:43 UTC, inclusi generazione, verifiche e replay).
