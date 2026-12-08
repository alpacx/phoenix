# AON-3V3-FCU-NORTH-MAC

Sul checkpoint LCSC 8718a38e, un tratto di +3V3_AON su F.Cu largo 0,20 mm
è sostituito da due spalle, due raccordi a 45° e una sezione da 0,32 mm
lunga 1,725 mm fra (5,400; 1,875) e (7,125; 1,875) mm. La sezione centrale
è traslata verso nord di 75 µm. Gli estremi originali rimangono a y1,950 mm.
Il DRC ha scartato l'allargamento in asse e la traslazione di 50 µm per
distanza insufficiente dal pad U12.4. Con 50 µm il DRC indicava 0,190 mm
contro 0,200 mm richiesti.

Il modello DC a 20 °C con rame esterno di 35 µm stima 7,265 → 5,825 mΩ
sull'intero tratto, inclusi i raccordi (−19,8%). Caduta sotto carico,
transitori e temperatura restano da misurare.

## Riproduzione

Usare KiCad 10.0.7. Aggiungere `KiCad.app/Contents/MacOS` al PATH ed
eseguire `python3 replay.py /percorso/nuovo` con il Python incluso in
KiCad. Il replay riusa pcbnew, il DRC nativo, il verificatore USB di
Phoenix e il protocollo di confronto di f62f37d6. Il candidato si trova
in `refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni producono lo
stesso PCB ed evidenza byte per byte.

Dopo refill e ricarica coincidono tutte le 121 firme DRC per UUID e XY.
Si conservano 289 aperture su 189 reti e 574 gruppi elettrici, comprese
917 verifiche pregresse, quattro del selettore USB, continuità fra i
cinque segmenti del ramo e quattro connessioni di ritorno GND locali.
I piani riempiti coincidono col padre. In1 e In4 coprono ciascuno
2.121 punti su 2.121 della fascia allargata.
Zero chiusure candidate e zero adottate.
