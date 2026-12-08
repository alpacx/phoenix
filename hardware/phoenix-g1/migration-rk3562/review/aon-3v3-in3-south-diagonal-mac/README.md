# AON-3V3-IN3-SOUTH-DIAGONAL-MAC

Sul checkpoint LCSC 8718a38e la pista +3V3_AON In3.Cu
f74f0b8a-5e7e-44fb-9437-e3644f94f3f8 passa da 0,20 a 0,25 mm fra
(15,80; 25,05) e (16,85; 24,00) mm. Il raccordo conserva l'asse e le
spalle da 0,20 mm. La variante da 0,40 mm sullo stesso tratto dava
0,1364 mm di distanza dalla via USB_CC_ENABLE_N
a8c4a958-ad8d-4e4d-aab4-9273bcb70b8e, contro il minimo di 0,20 mm.

Con KiCad 10.0.7, aggiungere Contents/MacOS di KiCad.app al PATH ed
eseguire `python3 replay.py /percorso/nuovo` con il Python incluso in
KiCad. Il replay riusa quello del lotto AON-3V3-IN3-SW-LEG-MAC, il DRC
nativo e la verifica Phoenix del selettore USB. Due esecuzioni hanno
prodotto PCB ed evidenza identici byte per byte. Il PCB candidato è
generato in `refill-candidate/phy-joint.kicad_pcb`.

Dopo refill e reload coincidono 121 firme DRC per UUID e XY, le 289
coppie di isole aperte su 189 reti e 574 gruppi elettrici. Verificate 917
coppie del layout, quattro coppie USB, la continuità fra i tre segmenti
del raccordo e quattro ritorni GND locali. Le geometrie dei piani In1
e In4 coincidono con quelle del padre e coprono tutti i 2121 campioni
per piano sul tratto allargato. Zero chiusure candidate e adottate.

Per il raccordo completo di 3,041 mm il modello DC a 20 °C con rame
da 18 µm stima 14,561 → 13,139 mΩ (−9,8%). Caduta di tensione e
temperatura in esercizio richiedono misure a banco.
