# AON-3V3-FCU-WEST-SHELF-MAC

Su una copia del checkpoint LCSC 8718a38e, il tratto orizzontale F.Cu di
+3V3_AON conserva gli estremi (8,450; 14,550) e (6,850; 14,550) mm.
La sezione centrale, lunga 0,680 mm, passa da 0,20 a 0,30 mm e si
sposta di 0,090 mm verso +Y. Due raccordi a 45° larghi 0,20 mm
uniscono la sezione alle spalle originali. La modifica resta entro
x 7,05–8,25 mm e y 14,25–14,85 mm.

Sul PCB ricaricato dopo il riempimento, coincidono le 121 firme DRC
per UUID e XY, i 574 gruppi elettrici e le coppie di isole associate
alle 289 aperture su 189 reti. Il ramo conserva 21 pad connessi e i
quattro ritorni GND più vicini. I 2.121 campioni della nuova sezione
ricadono tutti sul rame di riferimento sia su In1 sia su In4. I piani
riempiti coincidono geometricamente col padre. La copia combinata
con il selettore verifica 917 coppie del layout e quattro USB.

La lunghezza totale passa da 1,600 a 1,675 mm. Il modello DC a
20 °C con rame esterno da 35 µm stima 3,941 → 3,566 mΩ (−9,5%)
per il tratto completo. Caduta sotto carico, transitori e temperatura
restano da misurare. Chiusure candidate e adottate pari a zero.

## Riproduzione

Usare KiCad 10.0.7 con il suo Python e `kicad-cli` nel PATH.
Eseguire `python3 replay.py /percorso/nuovo` da questa cartella.
Il replay deriva dal coupon 30165138 e riusa pcbnew, DRC nativo e
verificatore USB del progetto. Il PCB salvato è in
`refill-candidate/phy-joint.kicad_pcb`. SHA-256, UUID della posa,
continuità e risultati sono in `evidence.json`. Due replay hanno
generato PCB e risultati identici byte per byte.
