# AON-3V3-FCU-NW-RISE-MAC

Su +3V3_AON F.Cu, la sezione centrale del tratto f03cfb3c passa da
0,20 a 0,34 mm per 0,78 mm e si sposta verso ovest di 0,05 mm.
Due raccordi da 0,20 mm a 45° collegano la nuova sezione ai tratti
terminali originari. Il delta di rame è entro x5,30–6,00 e
y4,45–5,75 mm. Gli estremi sono (5,65; 5,75) e (5,65; 4,45) mm.

Dopo refill e ricarica si conservano 121 firme DRC per tipo, severità,
UUID e posizione, 289 aperture fra le stesse isole su 189 reti e
574 gruppi elettrici. Passano 917 coppie del layout e 4 del selettore
USB. Tutti i nuovi segmenti raggiungono il ramo originario da
21 piazzole. I gruppi delle quattro vie GND vicine e le geometrie
riempite coincidono col padre. In1 e In4 coprono ciascuno tutti i
2.121 punti campionati sulla sezione allargata.

Il modello a striscia di rame da 35 µm a 20 °C stima 3,202 → 2,513 mΩ
sul tratto (−21,5%), con lunghezza 1,300 → 1,341 mm. Caduta sotto carico,
temperatura e transitori richiedono misure. Zero chiusure candidate
e zero adottate.

## Riproduzione

Con KiCad 10.0.7, il Python di KiCad e kicad-cli nel PATH, eseguire
`python3 replay.py /percorso/nuovo` da questa cartella. Il replay riusa
il coupon ce24c598, il DRC nativo, pcbnew e il verificatore USB del
progetto. Due esecuzioni producono byte identici per
`refill-candidate/phy-joint.kicad_pcb` e [evidence.json](evidence.json).
