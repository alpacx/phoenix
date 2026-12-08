# AON-3V3-FCU-NW-LINK-MAC

Sul checkpoint LCSC `8718a38e`, il tratto +3V3_AON su F.Cu
`af4882d3-384b-4994-bd68-515fc2a670cc` conserva gli estremi. La sezione
centrale di 0,650 mm passa da 0,20 a 0,30 mm ed è traslata di 75 µm verso
ovest. Due raccordi a 45° e le spalle mantengono la larghezza di 0,20 mm.
Il confronto dei PCB ricaricati dopo refill conferma che il resto della
scheda, comprese le zone riempite, è identico.

La prima prova, con 0,30 mm e 40 µm di traslazione verso est, introduceva
tre violazioni di clearance verso l’oggetto
`291ec00c-18ce-47f6-a0dc-107a08f3b253` a (5,65; 2,55) mm. La posa
consegnata conserva le 121 firme DRC del padre per categoria, severità,
UUID e coordinate. Restano 289 aperture su 189 reti, con le stesse coppie
di isole e gli stessi 574 gruppi elettrici. Verificati anche 917 collegamenti
del checkpoint, quattro coppie del selettore USB e i gruppi dei quattro
via di ritorno più vicini. Su In1.Cu e In4.Cu tutti i 2.121 punti
campionati per strato ricadono sul rame GND.

Con rame esterno da 35 µm a 20 °C, la resistenza DC stimata per il tratto
passa da 2,955 a 2,575 mΩ (−12,9%). La stima riguarda la sola geometria
delle piste. Chiusure candidate e adottate pari a zero.

Per riprodurre, aggiungere la directory `MacOS` di KiCad al PATH ed
eseguire `replay.py /tmp/phoenix-aon-nw-link-replay` con il Python
incluso in KiCad e una directory di destinazione ancora inesistente.
Lo script riusa le verifiche KiCad e USB del progetto. Il file
`evidence.json` contiene coordinate, UUID e hash del PCB generato in
`refill-candidate/phy-joint.kicad_pcb`. Due esecuzioni indipendenti
riproducono lo stesso PCB e lo stesso file delle evidenze.
