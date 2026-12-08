# AON-3V3-IN3-OUTER-MAC

Su checkpoint LCSC 8718a38e, variante della pista +3V3_AON In3.Cu
709faf13-4e37-4ff9-954f-30034099ddfb. L'asse x8,40 e gli estremi restano fissi.
Il tratto centrale y19,25–20,75 mm passa da 0,20 a 0,30 mm.
Le prove a 0,35 mm da y18,00 fino a y21,50 o y20,50 hanno introdotto
una violazione di clearance verso gli oggetti 91ab7efa e b8911a1b rispettivamente.

Per riprodurre, aggiungere Contents/MacOS di KiCad.app al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad 10.0.7.
Lo script riusa la verifica Phoenix del lotto AON sud e il refill/DRC nativo di
KiCad. Il candidato è in refill-candidate/phy-joint.kicad_pcb. Due esecuzioni
hanno generato PCB ed evidenza identici byte per byte.

Dopo il reload, 121 firme DRC per UUID e XY coincidono. Le 289 aperture su
189 reti mantengono le stesse coppie di isole. Sono conservati 574 gruppi
elettrici, 917 coppie del layout e 4 coppie USB. I tre segmenti del ramo
risultano connessi e i quattro ritorni GND locali conservano le proprie isole.
In1 e In4 sono identici dopo refill, con copertura di 2121/2121 campioni
per piano sotto il tratto allargato.

Per il segmento completo di 6,25 mm il modello DC a 20 °C con rame da
18 µm stima 29,931 → 27,536 mΩ. Corrente, caduta effettiva e temperatura
restano da verificare a banco. Zero chiusure candidate e adottate.
