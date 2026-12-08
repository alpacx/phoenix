# AON-3V3-FCU-INNER-SHELF-MAC

Sul checkpoint LCSC 8718a38e la posa F.Cu di +3V3_AON conserva gli
estremi (13,000; 16,750) e (14,550; 16,750) mm. La sezione centrale
larga 0,32 mm corre per 0,77 mm a y = 16,680 mm, con due raccordi
a 45° larghi 0,20 mm. La larghezza originaria era 0,20 mm. L'intervento
resta nella finestra prenotata x13,10–14,45 mm e y16,45–17,00 mm.
Posa separata dal settore U1-escape, ancora prenotato dal titolare.

Dopo refill e ricarica, tutte le 121 firme DRC coincidono per tipo,
severità, UUID e XY. Restano 289 aperture sulle stesse 189 reti e
fra le stesse coppie di isole. Sono conservati i 574 gruppi
elettrici, i 21 pad del ramo e i gruppi delle quattro vie GND vicine.
La copia combinata verifica 917 coppie del layout e quattro USB.
Le geometrie riempite coincidono col padre. La sezione allargata
ricade sul rame GND in tutti i 2.121 campioni, sia su In1 sia su In4.

Il modello a striscia di rame da 35 µm a 20 °C stima 3,817 → 3,249 mΩ
per il tratto intero (−14,9%), con lunghezza 1,550 → 1,608 mm.
È una stima del solo tratto. Caduta sotto carico, temperatura e
risposta ai transitori restano da misurare. Zero chiusure candidate
e zero adottate.

## Riproduzione

Con KiCad 10.0.7, il Python di KiCad e `kicad-cli` nel PATH, eseguire
`python3 replay.py /percorso/nuovo` da questa cartella. Il replay
riusa la procedura del coupon dcd8eec0, pcbnew, il DRC nativo e
il verificatore USB del progetto. Le coordinate e gli UUID in
`replay.py` costituiscono il delta. Il file risultante è
`refill-candidate/phy-joint.kicad_pcb`. Due replay hanno prodotto PCB
ed evidenza identici byte per byte. Hash e misure in `evidence.json`.
