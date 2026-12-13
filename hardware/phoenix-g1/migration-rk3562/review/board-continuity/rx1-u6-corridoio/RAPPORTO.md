# RX1 tra il clamp U7 e il mux U6

**159 aperture su 144 reti.** PCB SHA-256 `af301d3ee0aa80298af52fe63a73022fbb6e6bd3100de69a6e2dee81f9f6762c`. Deriva dal PCB `9aa78d4368bd29ba203cc09fb62900ab45b2623f85fee736f458f646cf9a8014`, adottato in `59e8a96f3ca77fd8dbd1e98f1e530b4f57adddd1`. Manifest `layout-auto-161-9aa78d43.json` SHA-256 `40f6d51a3c8a0a64a2c0da4707daf46892d089ac3d5c9a75647482348d7505de`.

Riproduzione dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rx1-u6-corridoio.sh

## Geometria

**J1.B11, U7.4 e U6.15** condividono la stessa isola P. **J1.B10, U7.5 e U6.14** formano quella N. TX1 invariata. RX1 attraversa in B.Cu il passaggio a nord delle vie del pad esposto di U6. Le due piste da 0,20 mm restano parallele da x11,788 a x19,56 a interasse 0,414. Gap minimo fra le piste lungo tutta la coppia 0,205271 mm su B e 0,200000 su F.

| Assi in mm | P | N |
| --- | ---: | ---: |
| J1 alla via di fila | 1,132166 | 1,027968 |
| B fino alla via di U7 | 4,462539 | 4,989708 |
| B da qui all'ultima via | 9,716370 | 9,249592 |
| F fino a U6 | 0,994183 | 1,037990 |
| J1 a U6 senza barilotti | 16,305257 | 16,305257 |
| Ramo separato dalla via a U7 | 0,756824 | 0,333853 |

I percorsi da J1 a U7 restano entrambi a 6,351528 mm. Il percorso al mux compensa sulla B la diversa distanza alla via intermedia. Le due transizioni sul percorso principale e la terza verso il clamp sono tutte da 0,45/0,20 mm. La differenza fra i rami, le discontinuità alle via e gli effetti dei componenti richiedono verifica SI ed ESD.

## Ritorni, alimentazione e margini residui

* **Massa.** 311 vie comuni contro 309. Due spostate e due aggiunte. Ai nuovi cambi di strato RX1 la via di massa più vicina è a 1,144 mm per P e 0,777 per N. Nessuna distanza via–massa ereditata aumenta. Il raccordo CC_OUT1 presso U14 passa da una via di 0,60/0,30 a una di 0,45/0,20 con ritorno da 1,874 a 0,803 mm. L'altra via CC_OUT1 migliora da 1,422 a 0,671. CC_OUT2 passa da 1,134 a 0,756.
* **Piani.** In1 e In4 in un pezzo, perdita 1,974848 e recupero 1,333553 mm² per piano. Nessuna scopertura oltre gli antipad propri sui 55 oggetti piani modificati. Su 20 proiezioni che intersecano la perdita, 18 sono interamente riferite al netto degli antipad. Su due tratti In3 di WIFI_VBAT invariati, 678f3ab e 7a83897, il ritaglio intercetta 0,000388 µm² per oggetto. L'area preesistente esterna agli antipad di 2.625,9089145 µm² su ciascuno resta identica. Sottratta nei due versi la geometria esterna agli antipad, differenza zero. Proiezioni di 98 oggetti delle coppie controllate su entrambi i PCB, 141 con i servizi sul selettore più sei tratti della variante.
* **Servizi.** R603 prende AON da C1107 dopo lo spostamento dei due passivi. R602 resta connessa. C1646.2 si richiude sulla via vicina di C1648.2. ENABLE attraversa RX1 in In3 con due transizioni aggiuntive, ritorni a 0,699 e 0,711 mm. La linea cresce di 0,640 mm. La deviazione In2 di VBUS_PROTECTED resta larga 1,50 mm e si allunga da 7,568 a 7,618 mm. Raggio di erosione di 749 µm, 149 sull'alimentazione del bypass, 109 sul suo ritorno e 99 sui segnali.
* **Fabbricazione.** Margine nullo oltre i 200 µm sul fronte al passo di U6 per RX1, GND e CC. Sul retro restano 6,317 µm presso C1107 e 7,934 fra N ed ENABLE. Verificate 50 distanze sul Gerber B del selettore, inclusi i 9 µm residui foro–ENABLE presso il ritorno di U14. Minimo tra courtyard 47 µm. Anelli da 125 µm o maggiori. Tra fori rimangono 170,562 µm oltre 250, verso gli SMD 28,639 oltre 250 e 55,601 oltre 100 per la stessa rete. Foro verso rame dei piani da circa 0,499 µm oltre la regola. I 23 inviluppi AON conservano almeno 3,270 µm di margine.

## Prove

Ricarica dopo riempimento, 2.008 pad, 1.049 coppie pregresse e due nuove, 851 controlli locali, le quattro coppie del selettore. Gruppi da 446 a 444 solo per le due unioni, tre tagli doppi e due singoli. Le 121 firme via_dangling per UUID, posizione, tipo e gravità rimangono identiche. Registrati a parte i marcatori delle aperture. Controllati progetto, librerie, regole, keepout e riserve. Da qualificare impedenza, skew elettrico, ESD, corrente, assemblaggio e CAM.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Misure](margini.json)
