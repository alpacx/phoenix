# AON-3V3-IN3-NW-DIAGONAL-MAC

Sul checkpoint LCSC 8718a38e il tratto centrale della diagonale +3V3_AON
In3.Cu 893c8259-895b-48ba-ae6a-749693e7a030 passa da 0,20 a 0,30 mm
fra (9,67; 14,97) e (9,38; 14,68) mm. Il tratto allargato misura
0,410 mm. Asse ed estremi restano fissi e le due spalle conservano 0,20 mm.

Con KiCad 10.0.7, aggiungere Contents/MacOS di KiCad.app al PATH ed
eseguire `python3 replay.py /percorso/nuovo` con il Python incluso in
KiCad. Il replay deriva da ccdbd460 e riusa pcbnew, il DRC nativo e
il verificatore Phoenix del selettore USB. Due replay danno lo stesso
PCB ed evidenza byte per byte. Il candidato è generato in
`refill-candidate/phy-joint.kicad_pcb`.

Dopo refill e ricarica, 121 firme DRC coincidono per UUID e XY.
Restano 289 aperture su 189 reti e 574 gruppi elettrici. Verificate
917 coppie pregresse, quattro verifiche USB, la continuità fra i tre
segmenti del raccordo e quattro ritorni GND locali. Le geometrie
riempite in In1 e In4 coincidono con il padre. Ciascun piano copre
891 dei 2121 punti campionati sulla fascia allargata.
Zero chiusure candidate e zero adottate.

Il modello DC del tratto completo di 0,919 mm con rame interno
da 18 µm a 20 °C stima 4,402 → 3,747 mΩ (−14,9%).
Caduta sotto carico e temperatura in esercizio richiedono misure a banco.
