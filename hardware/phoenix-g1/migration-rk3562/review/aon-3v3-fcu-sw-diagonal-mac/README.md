# AON-3V3-FCU-SW-DIAGONAL-MAC

Su copia del checkpoint LCSC 8718a38e, allargato da 0,20 a 0,35 mm
il tratto F.Cu +3V3_AON `49f610e4-45ba-45b9-8f6f-bb0bb19bb97a`,
da (6,050; 26,850) a (7,700; 25,200) mm. L'intero tratto di
2,333 mm mantiene asse ed estremi nella finestra prenotata.

Dopo refill e ricarica, 121 firme DRC coincidono per tipo, severità,
UUID e XY. Coincidono anche 574 gruppi elettrici e le coppie di gruppi
delle 289 aperture su 189 reti. Il controllo di continuità del progetto
passa per 917 coppie del layout e quattro coppie USB. I 21 pad sul ramo
e i gruppi delle quattro vie GND vicine mantengono le continuità.
La geometria dei piani coincide e i 2.121 punti campionati sotto la
pista sono coperti su entrambi i riferimenti GND In1 e In4.

Il modello a sezione rettangolare, con rame esterno da 35 µm a 20 °C,
stima 5,747 → 3,284 mΩ (−42,9%) per il solo tratto. Corrente, caduta
sotto carico, transitori e temperatura restano da verificare su banco.
Chiusure candidate 0. Chiusure adottate 0.

## Riproduzione

Con KiCad 10.0.7, aggiungere `KiCad.app/Contents/MacOS` al PATH
ed eseguire `python3 replay.py /percorso/nuovo` con il Python incluso
in KiCad. Il replay deriva dal lotto 2296afed e riusa pcbnew, il DRC
nativo e il verificatore USB del progetto. Il PCB risultante è
`refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni hanno prodotto
lo stesso PCB e lo stesso rapporto. [Misure e SHA-256](evidence.json)
