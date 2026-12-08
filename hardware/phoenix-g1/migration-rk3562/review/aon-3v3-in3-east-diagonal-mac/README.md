# AON-3V3-IN3-EAST-DIAGONAL-MAC

Sul checkpoint LCSC 8718a38e la sezione centrale della pista +3V3_AON
In3.Cu 9d011568-7c3c-42dc-9639-b1a2b4233998 passa da 0,20 a 0,35 mm
fra (19,15; 22,30) e (21,95; 19,50) mm. Il tratto allargato misura
3,960 mm. Asse ed estremi del percorso restano gli stessi e le due
spalle conservano 0,20 mm.

Con KiCad 10.0.7, aggiungere Contents/MacOS di KiCad.app al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad.
Il replay deriva da fdbb73a7 e riusa pcbnew, il DRC nativo e il
verificatore Phoenix del selettore USB. Due esecuzioni hanno prodotto
PCB ed evidenza identici byte per byte. Il candidato si trova in
`refill-candidate/phy-joint.kicad_pcb` nella directory generata.

Dopo refill e reload coincidono 121 firme DRC per UUID e XY, 289 coppie
di isole aperte su 189 reti e 574 gruppi elettrici. Verificate 917
coppie del layout, quattro coppie USB, la continuità fra i tre segmenti
del raccordo e quattro ritorni GND locali. I piani In1 e In4 conservano
la geometria del padre e ciascuno copre tutti i 2121 campioni sul tratto
allargato. Zero chiusure candidate e adottate.

Il modello DC del tratto completo di 6,647 mm, con rame interno da
18 µm a 20 °C, stima 31,831 → 23,704 mΩ (−25,5%). La caduta sotto
carico e la temperatura in esercizio richiedono misure a banco.
