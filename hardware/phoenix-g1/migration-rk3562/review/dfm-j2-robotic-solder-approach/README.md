# DFM-J2-ROBOTIC-SOLDER-APPROACH

La saldatura robotizzata dal retro è geometricamente fattibile nel modello su **16/16 terminali PTH di J2**, inclusi SHIELD0 e SHIELD1, con una punta verticale cava e una faccia sagomata secondo il terminale. Con errore radiale di 0,25 mm, durante la corsa il gioco residuo minimo è **0,250 mm per la punta** e **0,727 mm per il filo**. Il risultato giustifica una verifica con l’assemblatore come alternativa al pallet. La sostituzione del processo rimane subordinata alle quote reali e a una prova di saldatura.

Il lotto wave-pallet sullo stesso PCB ha riprodotto le interferenze con C2002.1 e U23.8. Nel modello robotizzato, P2 e SHIELD1 passano con una sagomatura sul lato dei rispettivi componenti. Il limite viene dal contorno B.CrtYd di C2002 e U23. I relativi pad B.Mask sono protetti a loro volta.

[Pose, profili, limiti e verifiche in JSON](measurements.json) · [Modello numerico](study.py)

## Pose di studio

Coordinate PCB assolute in mm, con Y crescente verso il basso. Z = 0 è la superficie posteriore, Z positivo va verso il robot. La punta parte a Z = 3,00 mm, scende verticalmente sull’asse del PTH e ripercorre la traiettoria in retrazione. Il punto di contatto è un testimone nominale a Z = 0. Al variare dell’errore di posa, il contatto può avvenire in un altro punto della stessa faccia. Il filo entra a 9,09° dalla normale. L’azimut indica il verso dalla zona di contatto verso l’ingresso del filo ed è misurato da +X verso +Y.

Il diametro tondo massimo è il limite geometrico della punta tonda centrata, da leggere insieme all’alesaggio minimo. Per la punta sagomata il grezzo misura Ø1,964 mm sui segnali, Ø2,140 mm sui LED e Ø2,599 mm sugli schermi. La sezione si ricostruisce con il poligono regolare di 128 vertici inscritto nel grezzo e i semipiani riportati nel JSON. Le dimensioni X × Y sono l’ingombro della sezione dopo il taglio. Per fabbricare o programmare l’utensile, usare le quote con piena precisione del JSON.

| Pad | Asse X; Y | Contatto X; Y | Ø tondo max | Sezione X × Y | Azimut filo | Gioco punta / filo | Limite punta |
|---|---|---|---:|---|---:|---|---|
| P1 | 69,810; 25,720 | 70,357; 26,179 | 1,466 | 1,715 × 1,964 | 90° | 0,250 / 1,101 | C2002 |
| P2 | 72,350; 24,440 | 73,053; 24,564 | 1,106 | 1,964 × 1,535 | 285° | 0,250 / 0,727 | C2002 |
| P3 | 69,810; 23,180 | 70,513; 23,304 | 2,526 | 1,964 × 1,964 | 300° | 0,531 / 0,854 | U25 |
| P4 | 72,350; 21,900 | 72,897; 22,359 | 1,386 | 1,675 × 1,964 | 240° | 0,250 / 0,846 | C2008 |
| P5 | 69,810; 20,640 | 70,513; 20,764 | 2,526 | 1,964 × 1,964 | 300° | 0,531 / 0,854 | U25 |
| P6 | 72,350; 19,360 | 73,053; 19,484 | 2,552 | 1,964 × 1,964 | 0° | 0,544 / 1,401 | J2.P4 |
| P7 | 69,810; 18,100 | 70,513; 18,224 | 2,526 | 1,964 × 1,964 | 300° | 0,531 / 0,854 | U25 |
| P8 | 72,350; 16,820 | 72,897; 17,279 | 1,386 | 1,675 × 1,964 | 240° | 0,250 / 0,846 | C2009 |
| P9 | 69,810; 15,560 | 70,513; 15,684 | 2,026 | 1,964 × 1,964 | 300° | 0,281 / 0,854 | C443 |
| P10 | 72,350; 14,280 | 73,053; 14,404 | 2,478 | 1,964 × 1,964 | 240° | 0,507 / 1,586 | C443 |
| 11 | 83,590; 26,630 | 84,293; 26,754 | 2,376 | 2,140 × 2,140 | 180° | 0,368 / 2,152 | J2.12 |
| 12 | 83,590; 24,090 | 84,293; 24,214 | 2,376 | 2,140 × 2,140 | 345° | 0,368 / 2,327 | J2.11 |
| 13 | 83,590; 15,910 | 84,293; 16,034 | 2,376 | 2,140 × 2,140 | 180° | 0,368 / 2,327 | J2.14 |
| 14 | 83,590; 13,370 | 84,293; 13,494 | 2,376 | 2,140 × 2,140 | 0° | 0,368 / 2,148 | J2.13 |
| SHIELD0 | 75,640; 12,260 | 76,635; 12,435 | 1,666 | 2,599 × 2,132 | 60° | 0,250 / 1,576 | C431 |
| SHIELD1 | 75,640; 27,740 | 76,635; 27,915 | 1,446 | 2,599 × 2,022 | 180° | 0,250 / 1,232 | U23 |

La punta tonda verticale passa su **10/16**. Le riduzioni diametrali minime per entrare nel corridoio tondo, calcolate a partire dal diametro minimo con parete da 0,08 mm, sono 0,041 mm su P1, 0,401 su P2, 0,121 su P4 e P8, 0,434 su SHIELD0 e 0,654 su SHIELD1. Ognuna consumerebbe la parete richiesta a parità di alesaggio. Nei profili sagomati, il taglio radiale del grezzo sul semipiano limitante vale 0,429 mm presso P2 e 0,577 mm presso SHIELD1. Le traiettorie inclinate della stessa punta a 1° passano su 11–14 e SHIELD0/1. A 5° e 10° nessun terminale passa nell’insieme degli otto azimut provati per ciascuna inclinazione. Il JSON conserva anche gli esiti delle pose respinte.

## Modello e limiti

- I contorni di B.CrtYd e le aperture SMD B.Mask sono racchiusi da rettangoli estrusi in Z. Gli altri land J2 e i due NPTH sono conservati come ingombri durante ogni operazione, inclusi i terminali già saldati. Le giunzioni finite e le sporgenze NPTH devono rientrare nelle proiezioni usate. I 93 segmenti B.Cu della finestra sono rame sotto maschera nel modello. Le 31 vie censite verso il retro sono state controllate contro i flash B.Mask. Il rilievo si ferma a x68–90 e y10–30 e il modello impedisce anche all’inviluppo spazzato di oltrepassare la finestra. X90 coincide con Edge.Cuts.
- Contro ciascun ostacolo si sottraggono 0,25 mm di errore radiale e 0,002 mm di guardia geometrica. Il gioco minimo è verificato continuamente con il massimo della proiezione agli estremi della corsa rettilinea. Per il filo si sommano le proiezioni della corsa utensile e del tratto rettilineo del filo, con raggio 0,125 mm. La guida si assume sopra il volume di lavoro. L’uscita del filo passa in un canale dedicato della punta. Il modello esclude l’intersezione del canale con la faccia dalla prova di contatto.
- La faccia deve raggiungere l’anello comune a B.Cu e B.Mask. Si usa il cerchio inscritto anche per P1 quadrato. Una griglia di 0,025 mm copre il disco di errore, con una maggiorazione pari alla semidiagonale di ogni cella. In ogni cella almeno un punto della faccia, esterno all’alesaggio e al canale del filo, rimane sul land per tutti gli errori interni alla cella. La distanza residua minima dei testimoni dai limiti dell’anello è circa 0,031 mm. Per le traiettorie inclinate, l’asse della punta trasla e la faccia della punta resta parallela alla scheda. L’alesaggio incorpora la traslazione durante l’impegno del terminale.
- Gli inviluppi circolari dei terminali usano le diagonali di studio 0,50 × 0,50 mm per segnali e LED e 1,20 × 0,50 mm per le alette, maggiorate radialmente di 0,05 mm. La sporgenza posteriore massima ipotizzata è 2,00 mm. La [review meccanica di J2](../mech-connector-envelopes/README.md) riporta 1,45 mm minimi oltre il retro per i testimoni P9/P10, senza un massimo nel disegno. Servono riscontro dei profili e delle quote Z di terminali, perni, giunti, maschera, attrezzaggio e testa reale. Anche realizzabilità e rigidezza della parete sagomata, forza di contatto, accesso della guida, bagnatura e riempimento PTH richiedono verifica con l’assemblatore.

## Base e riproduzione

Prenotazione phoenix-server sul ramo `feature/dfm-j2-robotic-solder-approach`, al commit di prenotazione `b1e411f06d41dcb69bcef82f5ace6b4878772937` con padre `0de93d26bb7cdba97cc761409170d19c9146bb16`. La riga in lavorazione nel worktree `hardware`, il riferimento locale `origin/hardware` e il lock del lotto corrispondevano. Il perimetro autorizzato è di sola analisi. Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. Il PCB della copia e quello adottato hanno SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` prima e dopo.

Dalla root, predisporre una copia privata con la stessa struttura di `hardware/phoenix-g1`. Copiare i run LCSC e il PCB padre `runs/pmic-image-ldo-c468`, i manifest `layout-eth-cfg-ext-lcsc.json` e `layout-pmic-image-c468.json`, il selettore USB, `tools/drc_regression.py` e le librerie indicate in `fp-lib-table`. Nella sola copia risolvere gli URI assoluti storici del `fp-lib-table` del selettore verso le librerie copiate. `COPY` indica la directory `experiments` privata e `OUT` una directory di lavoro privata esistente. Usare KiCad CLI e Python con `pcbnew` 10.0.7. Il calcolo del corridoio usa soltanto la libreria standard Python.

```sh
P=hardware/phoenix-g1/migration-rk3562
LOT="$P/review/dfm-j2-robotic-solder-approach"
L="$COPY/phy-power-parallel"
R="$L/runs/eth-cfg-ext-lcsc"
B="$R/phy-joint.kicad_pcb"
M="$L/layout-eth-cfg-ext-lcsc.json"
git show "e8ca1735d19bce31e40bb12beffd62c90e4233ac:$P/review/dfm-j2-wave-pallet/study.py" > "$OUT/pallet.py"
mkdir -p "$OUT/cam"
kicad-cli pcb drc --format json -o "$OUT/drc.json" "$B"
kicad-cli pcb export gerbers --layers B.Cu,B.Mask,B.CrtYd,Edge.Cuts -o "$OUT/cam/" "$B"
kicad-cli pcb export drill --excellon-separate-th -o "$OUT/cam/" "$B"
python3 -B "$OUT/pallet.py" "$B" "$M" "$R/drc.json" "$OUT/drc.json" "$OUT/cam" "$OUT/pallet"
python3 -B "$COPY/usb-current-selector/verify_layout_delta.py" "$M" --output "$OUT/usb.json"
cmp "$R/usb.json" "$OUT/usb.json"
python3 -B "$LOT/study.py" "$B" "$M" "$OUT/pallet/measurements.json" \
  "$OUT/cam/phy-joint-B_Mask.gbs" "$OUT/usb.json" > "$OUT/robot.json"
cmp "$LOT/measurements.json" "$OUT/robot.json"
```

Il DRC nativo riproduce 121 firme `via_dangling` per tipo, severità, UUID e coordinate e 289 unioni aperte su 189 reti per conteggio per rete. La prova CAM riscontra 16 flash PTH su B.Cu e B.Mask, i due NPTH e il perimetro. Il selettore USB riproduce byte per byte il report con 917 coppie layout e quattro verifiche USB. Modifiche CAD **0**, chiusure elettriche nette **0**, aperture **289 → 289**.
