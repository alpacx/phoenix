# AON-3V3-IN3-SW-LEG-MAC

Variante sul checkpoint LCSC 8718a38e. La pista +3V3_AON
3025db81-c32e-4ff3-953a-70865694c025 su In3.Cu mantiene l'asse x8,65 mm,
gli estremi y23,60 e y25,30 mm e le spalle da 0,20 mm. La sezione tra
y24,00 e y24,60 mm passa a 0,40 mm. Estenderla fino a y24,90 mm
ha prodotto una clearance di 0,1083 mm rispetto al minimo di 0,20 mm
verso la via CC_OUT1_N 0d5767b9-b9b1-46f4-bbc4-f6f58c4475cd.

Con KiCad 10.0.7, aggiungere Contents/MacOS di KiCad.app al PATH ed
eseguire `python3 replay.py /percorso/nuovo` con il Python incluso in KiCad.
Il replay deriva dal lotto AON-3V3-IN3-OUTER-MAC e riusa il DRC nativo e
la verifica Phoenix del selettore USB. Scrive il PCB finale in
`refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni hanno prodotto
PCB ed evidenza identici byte per byte.

Dopo il reload coincidono 121 firme DRC per UUID e XY. Le 289 aperture
su 189 reti conservano le stesse coppie di isole. Sono verificati i tre
segmenti della pista, 574 gruppi elettrici, 917 coppie del layout,
4 coppie USB e quattro ritorni GND locali. I piani In1 e In4 sono
identici dopo refill e coprono 2121/2121 campioni ciascuno sul tratto
allargato. Zero chiusure candidate e adottate.

Per il segmento completo di 1,70 mm il modello DC a 20 °C con rame
da 18 µm stima 8,141 → 6,704 mΩ (−17,6%). Corrente, caduta effettiva
e temperatura richiedono verifica a banco.
