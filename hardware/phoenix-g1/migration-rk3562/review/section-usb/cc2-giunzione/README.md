# SECTION-USB · Giunzione frontale USB_CC2

**SOSPESO.** Il combinato privato collega U9.5 a U6.1 con 13 segmenti consecutivi su F.Cu. J1.B5 si innesta sulla PTH esistente a (13,800; 18,600) mm. Il raccordo da questa giunzione al nodo fisso passa da 2,067767 a **1,819239 mm**. L'Excellon perde un foro. Il taglio interrompe un gruppo CC2 e la riposa lo ripristina. **Nuove chiusure nette sulla copia 0, adottate 0.** [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure e hash verificati](summary.json)

## Presa in carico

Il registro operativo e la copia pubblicata su `origin/hardware` a `5caf8f80a11825fb6273ae45fef708d83eccf47b` hanno SHA-256 `873156be97ab7ddc322e0a584c6a983516d47802d19e94e8cb01d7c3811d42e2`. La riga SECTION-USB, lo stato della coda e i lock SECTION-USB e zona-sezione-USB concordano su phoenix-server, feature/section-usb e padre di prenotazione `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. I due file owner hanno SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato estratto dal commit di prenotazione e da origin/hardware ha lo stesso hash.

La nota **ADAPT-ee1fa81df19358c0** assegna cinque oggetti esistenti di USB_CC2 e due nuovi tratti, entro x13,04–14,34 e y18,49–20,26 mm. La consegna precedente riposava CC2 presso U7 e conservava entrambe le transizioni a est. La revisione CAM K3 e lo studio F3 appartengono a MEMORY. La finestra USB è disgiunta dalle due riserve terze in lavorazione U2.G9 e U2.T9 anche in proiezione. Sui piani è autorizzato il solo refill. Il lock storico USB, l'escape U1, STACK e le interfacce PWR, STORAGE, IO e PERIPHERALS si conservano fuori dal delta assegnato.

Al controllo iniziale erano disponibili 2 CPU, 9,3 GiB di RAM e 1,1 GiB su disco. La coda identificava SECTION-USB come unico esecutore, senza altri processi CAD visibili. Il replay usa una nuova directory privata con modo 0700. Prima di ogni delta controlla i lock KiCad e i descrittori di scrittura visibili per dispositivo e inode. Salva SHA sorgente, inventario della finestra, reti, UUID, XY, strati, ingombri e operazioni prima di spostare il rame. Il confronto integrale di footprint, piste, vie, regole, contorni e definizioni di zona lascia come differenze soltanto gli UUID prescritti e i due riempimenti. [Inventari pre-delta, partizioni, coppie e firme](evidence.zip)

## Taglio, ripristino e inverso

Tutte le coordinate sono in millimetri. Le piste modificate sono larghe 0,200 mm.

| Operazione | UUID | Strato e geometria |
|---|---|---|
| Conservare la giunzione | `0ec7abaf-5484-47c1-a720-0f4902494958` | PTH Ø0,450/0,200 a (13,800; 18,600), due rami frontali e uno posteriore sul combinato |
| Togliere | `094f87e4-e4a8-4964-9659-e5518b1db600` | B.Cu da (13,800; 18,600) a (14,000; 18,800) |
| Togliere | `6493e576-0463-4e9f-bec5-55040dfd605b` | B.Cu da (14,000; 18,800) a (14,000; 19,100) |
| Togliere | `f6a76524-c290-4590-9490-acf9e063ceec` | B.Cu da (14,000; 19,100) a (14,100; 19,200) |
| Togliere | `d5d78824-3a9a-4796-962f-e4fca2fb359e` | PTH Ø0,450/0,200 a (14,100; 19,200) |
| Togliere | `0ba73e53-c307-43cf-8f54-5778ef44e19a` | F.Cu da (14,100; 19,200) a (13,150; 20,150) |
| Aggiungere | `36324e9f-b643-518f-b7ad-68bdca8df355` | F.Cu da (13,800; 18,600) a (13,800; 19,500) |
| Aggiungere | `ccd53a7b-3d02-5e2a-94f8-567fcbf09e02` | F.Cu da (13,800; 19,500) a (13,150; 20,150) |

| Stadio dopo refill e reload | Aperture / reti | Isole di pad | Firme DRC | SHA-256 PCB |
|---|---:|---:|---:|---|
| Adottato C1612 + R1503 | 287 / 189 | — | 121 | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` |
| A, combinato di 3645fe44 | 287 / 189 | 573 | 123 | `a574571a9f8908a2d7f0d98259575d312715b65df2b39ffc39cdccbfb5351a6d` |
| Taglio CC2 | 288 / 190 | 574 | 124 | `958ffaafb015d69ffb048d0e3b87b93e5141e4089345458c12005c73713a8db8` |
| B, ripristino frontale | 287 / 189 | 573 | 123 | `926145936646a8ee19321f922ecf35740e6cbf5568b07b78d2e5fe7fa40c2fd2` |
| Inverso da B | 287 / 189 | 573 | 123 | identico ad A |

Nel taglio U6.1 perde i collegamenti con J1.B5 e U9.5. J1.B5–U9.5 resta continuo. Compare una sola firma temporanea `track_dangling` sul segmento `5887ddcc-9e64-4cbd-af4e-9c52f227722b` a (13,150; 20,150). Il ripristino riunisce i tre pad e recupera la partizione completa di A su ogni rete. Le 921 coppie pregresse e i quattro controlli USB passano anche sul taglio. La verifica dedicata di CC2 rileva l'interruzione. Le due firme `via_dangling` in più rispetto al PCB adottato erano già presenti sui lanci di U6.16/17 in A. Le 123 firme di B coincidono con A per tipo, severità, UUID e XY.

## Rame, foratura e ritorni

| Verifica CAD nominale | Misura sul combinato B |
|---|---:|
| Distanza minima del nuovo rame dal rame estraneo, soglia 0,200 mm | 0,400 mm dalla corona CC_OUT2_N sul tratto verticale, 0,653379 mm da un land sul diagonale |
| Riduzione del raccordo fra giunzione e nodo fisso | 0,248528 mm di rame e due cambi strato in meno sul percorso U9.5–U6.1 |
| Foro rimosso | Un solo colpo PTH Ø0,200 mm, (14,100; 19,200). Sequenza restante PTH e intero NPTH identici |
| Raggio continuo di GND centrato sul foro eliminato, soglia 0,200 mm | 0,244115 mm su In1 e In4, con 0,044115 mm di margine |
| Riferimento In1 mancante sul nuovo raccordo fuori dall'antipad conservato | 0 µm² su entrambi i segmenti, alla larghezza intera |
| Perdita aggiuntiva di riferimento sotto le piste fisse | 0 µm² su 5.118 piste riferite a In1 e 3.074 riferite a In4 |
| Ritorni U7.8 / U7.3 ai rispettivi centri PTH | 0,650000 / 1,091421 mm, zero lunghezza condivisa e corone coperte da GND su entrambi i piani |
| Sagome dei lanci U7.1 / U7.2 | 1,200 mm ciascuna, distacco fra bordi 0,300 mm, da rame estraneo 0,300 / 0,200 mm |

Sul Gerber In1 l'antipad della giunzione si unisce a un'apertura vicina. Per delimitare la sola esenzione del terminale, il replay registra sulla giunzione il contorno plottato di una PTH isolata di pari diametro e foro. Dentro le due piste verifica in entrambe le direzioni la coincidenza con l'area effettivamente scoperta. Il raggio del disco recuperato è la distanza minima dal centro a tutti i bordi del piano plottato. I Gerber di A riproducono l'artwork della precedente consegna. L'impedenza, la risposta ESD e le tolleranze CAM effettive restano da qualificare. [Sei Gerber e due Excellon per A e B](artwork.zip)

Lo screening su artwork fisso ha confrontato anche il gomito nell'ordine opposto e la congiungente diretta. Si ottengono rispettivamente 1,819239 e 1,680774 mm, con almeno 0,400 mm dal rame estraneo frontale. Sono misure di ingombro fra gli stessi due nodi CC2. La prova A/B completa riguarda il gomito prescritto a (13,800; 19,500).

## Gruppi della sezione

Il DRC del padre elenca 32 aperture dedicate USB-C più due add-on su 23 reti complessive. Il confronto per isole registra tutti i pad con UUID/XY sul padre, su A e su B. Nella finestra arriva la sola isola di C604.1 (MUX_TX2_N), per intersezione dell'ingombro del pad posteriore. Manca una seconda isola della stessa rete in ogni gruppo. [Inventario e cause per pad](../README.md#classificazione-delle-aperture) · [Verifiche pregresse del combinato](../u7-ritorni-separati/README.md)

| Gruppo | Aperture | Esito nella finestra autorizzata |
|---|---:|---|
| USB2 J1–U9 | 3 | Bloccato. Ponte J1.A7/B7 separato da U9.2 e tre isole DP su J1.B6/A6 e U9.1. La riposa attraversa il ponte DM nella riserva J1–U9. |
| SS TX1/TX2 e RX1/RX2 lato J1 | 4 per coppia, 16 in totale | Bloccati. Contatti J1, clamp U7/U8 e condensatori o terminali mux sono in isole distinte. I lanci TX1 di U7 e i ritorni sono verificati. Le ripose delle coppie richiedono il corridoio connettore. |
| Mux TX1/TX2 verso condensatori | 2 + 2 | Bloccati. Solo il land posteriore C604.1 raggiunge il perimetro. U6.20 e l'altro estremo della coppia sono esterni. Anche i due lanci esistenti U6.16/17 restano separati da C602/601.1 e richiedono il corridoio USB/STACK. |
| USB2 e SS lato U1 | 2 + 4 | Bloccati. I raccordi U9.1/2 e U6.6/7/9/10 terminano alle sfere isolate AF27/26, AD26/27 e AB26/27 nell'escape riservato. |
| VBUS detect e bypass analogici | 1 + 2 | Verificati il partitore e i gruppi locali dei due bypass. Bloccati gli accessi a U1.1P14, 1L14 e 1M15. Le sorgenti analogiche condivise attraversano PWR e l'escape U1. |
| USB add-on | 2 | Bloccato. J3.19/21 e U1.AE27/26 ricadono nelle interfacce IO e U1. |
| CC1/2, orientamento, selettore, protezione, alimentazione e masse locali | 0 dedicate | Verificati i gruppi di A, inclusi U9.3/8, U7.3/8, VBUS_RAW, VBUS_PROTECTED e USB_SHIELD. I rami remoti di rail e GND sono assegnati alle sezioni adiacenti. |

## Riproduzione

Dalla radice del worktree, con il runtime KiCad 10.0.7 ARM64 del server, il comando estrae padre e controllo in una nuova directory temporanea, esegue il taglio, il ripristino e l'inverso, poi confronta PCB, misure, inventari e artwork con la consegna locale. La normalizzazione dell'artwork rimuove le sole righe di data di generazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/cc2-giunzione/replay.sh
```

Due estrazioni indipendenti hanno riprodotto byte per byte A, taglio, B e inverso, oltre a `summary.json`, `evidence.zip` e `artwork.zip`. Tempo CAD trascorso dalla prima copia al completamento del secondo audit il 10 dicembre 2026 **0,0672 h** (4 min 02 s, 22:12:02–22:16:04 UTC). Il controllo finale dei file consegnati ha confermato gli stessi hash.
