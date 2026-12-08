# AON-3V3-FCU-WEST-LINK-MAC

Su una copia del checkpoint LCSC 8718a38e, il raccordo F.Cu +3V3_AON
`233e155c-dbfc-4766-b69b-c9435fbc53de` conserva gli estremi
(4,350 / 10,650) e (3,400 / 10,650) mm. L'allargamento in asse
a 0,35 mm lasciava 0,155 mm rispetto a R1101.2 con minimo di 0,200 mm.
La posa consegnata sposta l'asse di 60 µm verso sud su 0,430 mm
e raccorda gli estremi originali con due diagonali a 45° e spalle
da 0,20 mm. La lunghezza totale passa da 0,950 a 1,000 mm.

Per rame esterno da 35 µm a 20 °C, il modello a sezione rettangolare
stima la resistenza geometrica del tratto da 2,340 a 2,008 mΩ
(−14,2%). Caduta sotto carico, transitori e temperatura restano da
misurare.

## Riproduzione

Con KiCad 10.0.7, aggiungere `KiCad.app/Contents/MacOS` al PATH
ed eseguire `python3 replay.py /percorso/nuovo` con il Python incluso
in KiCad. Il replay riusa quello del lotto 4ff6529d, pcbnew, refill
e DRC nativi e il verificatore USB del progetto. Il PCB risultante
è in `refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni hanno
prodotto lo stesso PCB e lo stesso rapporto.

Dopo refill e ricarica coincidono le 121 firme DRC per UUID e XY,
i 574 gruppi elettrici, i gruppi ai due capi delle 289 aperture su
189 reti e la geometria dei piani. Il replay verifica la continuità
dei cinque segmenti, quattro vie GND vicine, 917 coppie del layout
e quattro del selettore USB. Sia In1 sia In4 coprono 2.121 punti
su 2.121 lungo la sezione allargata.
[Misure e hash SHA-256](evidence.json)

Chiusure candidate 0. Chiusure adottate 0.
