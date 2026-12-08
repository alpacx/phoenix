# AON-3V3-FCU-SOUTH-TIP-MAC

Su copia del checkpoint LCSC 8718a38e, il tratto F.Cu +3V3_AON
`166c7604-14c7-4307-a63a-4f93aea110b7` passa da 0,20 a 0,35 mm
tra (3,400; 28,800) e (3,400; 29,600) mm. L'asse e gli estremi restano fissi.
Il confronto dei PCB dopo refill rileva la sola modifica di larghezza.

Dopo ricarica coincidono 121 firme DRC per tipo, severità, UUID e XY,
574 gruppi elettrici e 289 aperture su 189 reti. Passano 917 verifiche di
continuità del layout e quattro verifiche USB. Restano connessi i 21 pad
del ramo e restano invariati i gruppi delle quattro vie GND vicine. Su
ciascuno dei piani GND In1 e In4 sono coperti 2.121 punti su 2.121 sotto
la pista allargata.

Il modello a sezione rettangolare con rame da 35 µm a 20 °C stima
1,970 → 1,126 mΩ (−42,9%) per il tratto da 0,8 mm. Caduta sotto carico,
transitori e temperatura richiedono verifica su banco. Zero chiusure
candidate e zero adottate.

## Riproduzione

Il replay riusa pcbnew, il DRC nativo e il verificatore USB del progetto,
adattando il controllo del lotto 71f4bd5d. Con KiCad 10.0.7 aggiungere
`KiCad.app/Contents/MacOS` al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad.
Il PCB risultante è `refill-candidate/phy-joint.kicad_pcb`.
[Misure e SHA-256](evidence.json)
