# AON-3V3-FCU-WEST-RISE-MAC

Sul checkpoint LCSC `8718a38e`, il segmento +3V3_AON su F.Cu
`0bcc4b0b-255a-4350-86d1-daab15519be2` conserva gli estremi
(2,100 / 8,650) e (2,100 / 6,850) mm. La sezione centrale passa da
0,20 a 0,35 mm per 0,800 mm e si sposta di 100 µm verso ovest.
Due diagonali a 45° e due spalle a 0,20 mm riprendono gli estremi.
La modifica resta entro x1,70–2,50 e y7,05–8,45 mm.

Il modello a sezione rettangolare, con rame esterno da 35 µm a 20 °C,
stima 4,433 → 3,793 mΩ sul tratto completo (−14,4%). La stima include
i raccordi. Caduta sotto carico, transitori e temperatura restano da misurare.

## Riproduzione

Aggiungere `KiCad.app/Contents/MacOS` al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad 10.0.7.
Il replay deriva da `feb4beb0` e riusa pcbnew, refill e DRC nativi,
insieme al verificatore USB del progetto. Il file generato si trova in
`refill-candidate/phy-joint.kicad_pcb`. Due replay producono lo stesso PCB
e lo stesso report. [Evidenza e SHA-256](evidence.json)

Dopo refill e ricarica coincidono le 121 firme DRC per UUID e XY,
i 574 gruppi elettrici e le 289 aperture su 189 reti. Il replay verifica
917 coppie del layout, quattro del selettore USB, la continuità dei cinque
segmenti e i gruppi delle quattro vie GND vicine. Il riempimento dei piani
coincide con quello del padre. In1 e In4 coprono ciascuno 2.121 punti
su 2.121 sotto la sezione allargata.

Chiusure candidate 0. Chiusure adottate 0.
