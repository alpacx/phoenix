# AON-3V3-FCU-WEST-BEND-MAC

Il raccordo F.Cu +3V3_AON `71022229-68d8-4b79-adc0-72e6a0799759`
conserva gli estremi (3,000 / 9,550) e (2,100 / 8,650) mm del checkpoint
LCSC 8718a38e. La prima posa verso est ha prodotto una clearance di
0,1271 mm contro 0,2000 mm presso il rame fca8762e. La posa consegnata
sposta la diagonale verso ovest di 35 µm e allarga 0,495 mm di pista da
0,20 a 0,35 mm. Due raccordi ortogonali e due spalle a 0,20 mm
riprendono gli estremi. La lunghezza totale passa da 1,273 a 1,302 mm.

Il modello a sezione rettangolare per rame esterno da 35 µm a 20 °C
stima 3,135 → 2,684 mΩ sul raccordo, incluse le spalle (−14,4%).
Caduta sotto carico, transitori e temperatura restano da misurare.

## Riproduzione

Aggiungere `KiCad.app/Contents/MacOS` al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad 10.0.7.
Il replay deriva da 5ba09efa e riusa pcbnew, refill e DRC nativi,
insieme al verificatore USB del progetto. Il file generato si trova in
`refill-candidate/phy-joint.kicad_pcb`. Due replay hanno prodotto lo
stesso PCB e lo stesso rapporto. [Evidenza e SHA-256](evidence.json)

Dopo refill e ricarica coincidono le 121 firme DRC per UUID e XY,
i 574 gruppi elettrici e le 289 aperture su 189 reti. Il replay verifica
917 coppie del layout, quattro del selettore USB, la continuità dei cinque
segmenti e i gruppi delle quattro vie GND vicine. I riempimenti coincidono
con quelli del padre. In1 e In4 coprono ciascuno 2.121 punti su 2.121
sotto la sezione allargata.

Chiusure candidate 0. Chiusure adottate 0.
