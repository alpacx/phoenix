# AON-3V3-FCU-WEST-DIAGONAL-MAC

Sul checkpoint LCSC 8718a38e la diagonale F.Cu di +3V3_AON mantiene
gli estremi originali (6,850 e 14,550 mm; 4,900 e 12,600 mm).
La sezione centrale fra (6,480 e 14,180 mm) e (5,370 e 13,070 mm)
passa da 0,20 a 0,32 mm per 1,570 mm. Le due spalle restano da
0,20 mm. La modifica è contenuta nel rettangolo x5,20–6,65,
y12,90–14,35 mm.

Il modello DC a 20 °C con 35 µm di rame stima 6,792 → 5,342 mΩ
sull'intero tratto, incluse le spalle (−21,3%). Restano da misurare
caduta sotto carico, transitori e temperatura.

## Riproduzione

Con KiCad 10.0.7, aggiungere `KiCad.app/Contents/MacOS` al PATH ed
eseguire `python3 replay.py /percorso/nuovo` con il Python incluso
in KiCad. Il replay riusa pcbnew, il DRC nativo, il verificatore USB
del progetto e il confronto di 2b447a67. Il candidato è generato in
`refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni hanno prodotto
PCB ed evidenza byte per byte identici.

Dopo riempimento e ricarica coincidono le 121 firme DRC per UUID e XY.
Si conservano 289 aperture su 189 reti, 574 gruppi elettrici, 917
coppie pregresse e quattro del selettore USB. I tre segmenti del ramo
sono continui e conservano i 21 pad connessi e i quattro ritorni GND
locali. La geometria dei piani coincide con quella di partenza.
In1 e In4 coprono ciascuno 2.121 punti su 2.121 della sezione allargata.
Chiusure candidate e adottate pari a zero.
