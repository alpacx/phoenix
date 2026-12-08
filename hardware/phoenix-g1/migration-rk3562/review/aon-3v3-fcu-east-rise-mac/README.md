# AON-3V3-FCU-EAST-RISE-MAC

Il tratto F.Cu di +3V3_AON conserva gli estremi (18,000; 23,450) e
(18,000; 21,200) mm. La sezione centrale passa da 0,20 a 0,32 mm
per 1,21 mm e si sposta verso ovest di 0,05 mm. Due raccordi a 45°
da 0,20 mm riportano la pista all'asse originario. Il delta resta
nella finestra x17,65–18,35 mm e y21,40–23,25 mm. La zona U1-escape
è prenotata e resta fuori dal perimetro di questo lotto.

Dopo riempimento e ricarica KiCad conserva 121 firme DRC per tipo,
severità, UUID e posizione. Le 289 aperture su 189 reti restano
fra le stesse isole. Sono conservati i 574 gruppi di piazzole,
la continuità del rame riposato verso il ramo e i gruppi delle
quattro vie di ritorno più vicine. Sulla copia combinata passano
917 coppie del layout e quattro del selettore USB. I riempimenti
coincidono con quelli del padre, con copertura GND della sezione
allargata in 2.121 campioni su ciascuno dei piani In1 e In4.

Il modello a striscia di rame da 35 µm a 20 °C stima 5,541 mΩ
prima e 4,526 mΩ dopo, una riduzione del 18,3% sul solo tratto.
La lunghezza totale passa da 2,250 a 2,291 mm. Caduta sotto carico,
temperatura e comportamento ai transitori richiedono misure.
Zero chiusure candidate e zero adottate.

## Riproduzione

Con KiCad 10.0.7, il Python di KiCad e kicad-cli nel PATH, eseguire
`python3 replay.py /percorso/nuovo` da questa cartella. Il replay
riusa la procedura del coupon 3af0df2e, pcbnew, il DRC nativo e
il verificatore USB del progetto. Coordinate e UUID nel replay
definiscono la modifica. Due esecuzioni hanno prodotto lo stesso
`refill-candidate/phy-joint.kicad_pcb` e la stessa evidenza byte per byte.
Gli hash sono in [evidence.json](evidence.json).
