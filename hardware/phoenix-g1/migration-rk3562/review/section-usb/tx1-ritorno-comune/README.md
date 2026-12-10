# SECTION-USB · ritorno comune dei lanci TX1

**SOSPESO.** Sul combinato privato la nuova via GND raggiunge In1, In4 e C1663.2. Dista 0,674463 mm dalla PTH di U6.17 (P) e 0,801365 mm da quella di U6.16 (N). La riposa di +1V1_LPDDR4 ripristina C1663.1 verso U2.AB4 ed entrambi i lati della dorsale. Le 287 aperture su 189 reti comprendono ancora U6.17–C601.1 e U6.16–C602.1. Saldo del lotto sulla copia **0 chiusure nuove**. Saldo adottato **0**. [PCB combinato](combined/phy-joint.kicad_pcb) · [Misure e hash](summary.json)

## Presa in carico

Il BACKLOG operativo coincide byte per byte con quello di `origin/hardware` a `f8029855d6d033ba5d588e11776c4598e23235a0`, SHA-256 del file `eb9061f82fd28890ada598e3846c49892de26fc18279160a69f5a975014c2cef`. La nota **ADAPT-9e9316c9ffc20ccb** sulla riga *In lavorazione* assegna questa prova a phoenix-server. La coda indica SECTION-USB su `feature/section-usb`. Il branch riparte da `7113c3f983add1c5d4862a346073591f3659894e`. I file owner di SECTION-USB e zona-sezione-USB coincidono, SHA-256 `90873734790104820d7e35795acb02b83898cb4d6c5ec71bc4e6c0c73c19325f`. Entrambi indicano il worktree corrente e il padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`.

La finestra esplicita copre x18,35–20,50 e y16,98–18,20 mm. La nota autorizza il solo gomito +1V1_LPDDR4 su B.Cu, un raccordo GND su B.Cu e la sua PTH. Le altre sei sezioni server risultano sospese. Le finestre terze attive U2.G9 e U2.T9 sono esterne anche in proiezione. Il lock USB lato connettore, l’escape U1, il perimetro STACK e la revisione CAM MEMORY restano in carico ai rispettivi titolari. I controlli iniziali rilevano due CPU, 9,3 GiB di RAM disponibile, 2,2 GiB liberi su disco e nessun altro processo CAD visibile. Ogni replay usa una directory privata nuova con permessi 0700. Prima di ogni delta e inverso verifica i lock KiCad e i descrittori di scrittura visibili sulla sorgente.

Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato estratto dal commit padre, da HEAD e da origin/hardware ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il controllo A è il combinato con selettore e doppio lancio già verificato in [CC_OUT2_N](../cc-out2-antipad/README.md). Le 123 firme, i sei Gerber e i due Excellon ricalcolati su A coincidono con quelli archiviati nello stadio `bent-double` di quella consegna. La prova precedente muoveva una PTH CC e il relativo raccordo In3. La nota attuale interviene sul gomito di alimentazione per inserire una PTH GND comune. Il piazzamento di C1663, le due PTH di segnale, i lanci, il ponte CC, lo stack, il contorno, i fori meccanici e le regole coincidono con A.

## Taglio, ripristino e combinato

1. **A e taglio.** La via GND preesistente con la minore distanza massima dai due lanci è a (18,200; 19,650) mm, a 1,570032 mm da P e 1,640605 mm da N. Nel nuovo sito la corona ipotetica invaderebbe il vecchio rail di 94,474 µm. Il replay registra UUID, XY, larghezze e ingombri, rimuove i cinque segmenti del gomito fra (19,700; 17,300) e (19,480; 17,900) e accorcia il tratto `0fc4d69c-94d6-4cda-bf52-3231e66ccfe5` fino a (20,200; 17,850). Il tratto da questo innesto a (22,000; 17,700) conserva asse e larghezza. Si separa un solo gruppo di tre pad, C1663.1, C1668.1 e C1676.1, dagli altri 69 pad dell’isola del padre. C1663.1–U2.AB4 è l’unica coppia pregressa persa. Il taglio introduce una firma temporanea `track_dangling` sul tronco accorciato.
2. **Rail richiesto.** Quattro tratti contigui da 0,500 mm, lunghi in totale 0,821543 mm, passano per (19,880; 17,480), (19,880; 17,640) e (20,090; 17,850). Prima di aggiungere GND, il refill e il reload confermano che C1663.1 raggiunge sia `59222ffe-be70-431b-b36d-732b5c9b7fcc` sia il tronco `0fc4d69c`. Tornano le 573 partizioni del controllo A e tutte le 921 coppie.
3. **Ritorno verificato.** La PTH GND `a42d5f66-3997-51e6-a307-6f3af6abc76e` a (19,100; 17,920), Ø0,450/0,200 mm, raggiunge C1663.2 a (18,520; 17,150) mediante 0,964002 mm di rame B.Cu largo 0,300 mm. Rimane il precedente percorso C1663.2–C1107.2. La PTH arriva a entrambi i piani con l’intera corona nel rame GND plottato.
4. **Seconda geometria.** Dopo l’inverso del primo coupon, sullo stesso taglio di controllo si prova un rail a due tratti da 0,500 mm, passante per (19,700; 17,350). Misura 0,757107 mm e lascia 352,587 µm fra rail e corona GND. Anche questa posa ripristina da sola il gruppo, poi accetta la PTH e il raccordo. Entrambi gli inversi ricostruiscono A byte per byte. Per la consegna si conserva la geometria prioritaria del registro, con 353,734 µm fra rail e corona. [Inventari pre-delta, partizioni, firme e misure dei due confronti](checks.zip)

| Stadio dopo refill e reload | Aperture / reti | Firme DRC | Coppie pregresse + USB | SHA-256 PCB |
|---|---:|---:|---:|---|
| A, doppio lancio precedente | 287 / 189 | 123 | 921 + 4 | `f0a7fc5cb7202b672cbcce1faa1ccc0baa8586a5344408af72496fb54183665d` |
| Taglio diagnostico | 288 / 189 | 124 | 920 + 4 | `e947fde069c359f8434c1e97fc4c35d45fb7805cdde6f7ddf395cfffef7c2944` |
| Rail richiesto | 287 / 189 | 123 | 921 + 4 | `85b84dd8fdd44a7e45fb9e39df4590fb7c01da9684922d0dc89be86d4d64f3de` |
| **Rail richiesto + GND** | **287 / 189** | **123** | **921 + 4** | `4dcf98dc595c7efd197610770b929669783e5a54dcda2156ad73fedbedfc697d` |
| Rail a due tratti | 287 / 189 | 123 | 921 + 4 | `1f3dd78f742f9e7fa583ebf8f65a009a70df914e739f18fd16c026f30c8dc65f` |
| Rail a due tratti + GND | 287 / 189 | 123 | 921 + 4 | `faaea588ad6def5f82df0620e160cb7e217237e637d9e36902ca618e1985e4d6` |

Le 123 firme confrontate per tipo, severità, UUID e XY comprendono le 121 del PCB adottato e le due `via_dangling` dei lanci TX1 già presenti su A. I due combinati ripristinano l’insieme completo dei gruppi dei 1.685 pad assegnati. La lunghezza d’asse da U6.16 a N è 0,703126 mm, quella da U6.17 a P è 0,702966 mm. Lo scarto è 0,160 µm su 20 µm ammessi.

## Rame, foratura e riferimento

| Misura sul combinato prioritario | Risultato | Criterio |
|---|---:|---:|
| Centro GND–P / GND–N | 0,674463 / 0,801365 mm | ≤ 0,810 mm ciascuno |
| Minimo nuovo rame–rame estraneo | 224,463 µm, fra la corona GND e TX1_P | ≥ 200 µm |
| Minimo foro–land estraneo | 349,463 µm, su TX1_P | ≥ 250 µm |
| Minimo raccordo GND da 0,300 mm–rame estraneo | 252,488 µm | ≥ 200 µm |
| Minimo rail deviato–rame estraneo | 353,734 µm | ≥ 200 µm |
| Larghezza continua del rail | 500 µm su tutti i tratti e ai giunti | ≥ 500 µm |

La misura usa i flash e gli stroke dei sei Gerber. L’Excellon aggiunge un solo colpo PTH da 0,200 mm e ripete la sequenza NPTH. L’anello nominale è 125 µm, pari a 100 µm con un disassamento ipotetico di 25 µm. La proiezione a piena larghezza sulle regioni In1/In4 verifica 5.123 + 3.068 piste fisse, compresa la parte conservata del tronco. Perdita aggiuntiva di riferimento 0 µm². Anche sottraendo il disco del foro, il bordo del foro resta ad almeno 474,463 µm dalla proiezione delle altre piste sui sei strati. I nuovi tratti B.Cu risultano interamente coperti da In4. Impedenza differenziale, prestazioni USB e tolleranze effettive del fabbricante rimangono da qualificare. [Gerber e forature dei cinque stadi](artwork.zip)

## Classificazione della sezione

Il DRC ricalcolato sul padre conferma 32 aperture dedicate e 2 add-on su 23 reti. Dopo il combinato una sola isola di queste reti intercetta la finestra, U6.17. Nessuna seconda isola della stessa rete è raggiungibile nel perimetro. Il registro del lotto precedente dettaglia i gruppi per polarità e gli ostacoli lato connettore. [Inventario per pad e motivi per gruppo](../README.md#classificazione-delle-aperture) · [Confronto di tutte le isole USB su adottato, A e combinato](checks.zip)

| Gruppo | Aperture | Esito |
|---|---:|---|
| USB2 J1–U9 | 3 | Bloccato. DM richiede il ripristino di U9.2 al ponte J1.A7/B7. DP richiede J1.A6/B6 e U9.1 nel corridoio USB riservato. |
| SS TX1, TX2, RX1, RX2 lato J1 | 16 | Bloccati i quattro gruppi, quattro aperture ciascuno. J1, clamp U7/U8 e terminazioni richiedono posa appaiata e ritorni nel corridoio del connettore. |
| Mux TX1/TX2–condensatori | 4 | Verificati i lanci e il ritorno locale TX1. C601.1 e C602.1 sono a x10,98 e x11,48 mm. I terminali TX2 sono esterni. I tratti completi attendono la delega USB/STACK. |
| USB2 e SS lato U1 | 6 | Bloccati gli escape delle sfere AF27/AF26, AD26/AD27 e AB26/AB27, riservati su U1. |
| SOC_VBUS_DET e bypass analogici | 3 | Verificati il partitore e i gruppi locali dei bypass. Le sfere 1P14, 1L14 e 1M15 e le interfacce PWR sono esterne. |
| ADDON_USB_DM/DP | 2 | J3.19/21 e U1.AE27/AE26 richiedono i corridoi IO e U1. Il subentro server lato periferiche esclude l’escape U1. |
| Orientamento, ESD, VBUS e masse locali | 0 dedicate a questi gruppi | Conservati CC1/2, selettore, U9.3/8, gruppi VBUS_RAW e VBUS_PROTECTED, GND locale e USB_SHIELD. Aperture remote di alimentazione e massa attribuite alle sezioni adiacenti. |

## Riproduzione

Dalla radice del repository sul server KiCad 10.0.7 ARM64 eseguire il replay. Estrae da Git le dipendenze del checkpoint, stampa la directory privata e genera gli stadi, entrambi gli inversi, i rapporti DRC e gli artwork. Confronta gli archivi e il combinato con quelli consegnati. Nella normalizzazione degli artwork si omettono le sole righe di data di esportazione.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/tx1-ritorno-comune/replay.sh
```

Due replay completi in directory nuove hanno restituito gli stessi otto PCB di stadio, entrambi gli archivi e il riepilogo byte per byte. Tempo CAD trascorso dalla prima copia privata alla verifica finale il 10 dicembre 2026, **8 min 40 s (0,1444 h)**, dalle 20:40:54 alle 20:49:33 UTC, inclusi diagnostica e replay.
