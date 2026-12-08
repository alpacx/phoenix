# AON-3V3-FCU-WEST-VERTICAL-MAC

Su copia del checkpoint LCSC 8718a38e, il tratto +3V3_AON F.Cu
`cd7e4ecd-4e8a-4446-b1cd-0332ee50f2fa` passa da 0,20 a 0,24 mm
tra (4,900, 12,600) e (4,900, 11,200) mm. Il confronto dei PCB dopo
refill rileva soltanto la modifica della larghezza. Le prove a 0,35 e
0,30 mm sullo stesso asse generano entrambe una violazione di clearance
verso R1903.1 (VBUS_RAW), UUID `5b63badc-92c5-44ed-a517-dc8661d7a549`,
a (4,175, 12,000) mm.

Dopo ricarica coincidono 121 firme DRC per tipo, severità, UUID e XY,
574 gruppi elettrici e 289 aperture su 189 reti. Passano 917 verifiche di
continuità del layout e quattro del selettore USB. Restano connessi i 21 pad
del ramo e si conservano i gruppi delle quattro vie GND vicine. Su In1 e
In4 il rame GND copre tutti i 2.121 punti campionati per piano sotto la pista.

Per il tratto da 1,4 mm, il modello a sezione rettangolare con rame da
35 µm a 20 °C stima 3,448 → 2,873 mΩ (−16,7%). Caduta sotto carico,
transitori e temperatura richiedono verifica su banco. Aperture chiuse
nel candidato e nel PCB adottato: zero.

## Riproduzione

Il replay adatta il lotto d99e0f8b e riusa pcbnew, il DRC nativo e
il verificatore USB del progetto. Con KiCad 10.0.7 aggiungere
`KiCad.app/Contents/MacOS` al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad.
Il PCB risultante è `refill-candidate/phy-joint.kicad_pcb`.
[Misure e SHA-256](evidence.json)
