# MAIN-5V-IN3-LOWER-VERTICAL-MAC

Su In3.Cu il tratto +5V_MAIN bd1bb943-e671-49c6-ae74-356fe5840a2e
conserva gli estremi (52,50 / 24,05) e (52,50 / 27,35) mm. La sezione
fra y25,20 e y26,00 mm passa da 1,00 a 1,32 mm e si sposta 0,18 mm
verso est. Due raccordi a 45° e le code originali da 1,00 mm
mantengono la continuità con il rame esistente. Il delta di rame
rientra nella finestra prenotata x51,65–53,35 e y24,45–27,05 mm.

Le pose da 1,40 mm con asse x52,60 mm, provate con termine a y26,30
e y26,00 mm, hanno introdotto una violazione verso EXP_SPI_MOSI
941a78e8-87a3-4c71-9f65-ea3b0fe24e92. La seconda misura DRC riporta
0,10 mm contro 0,20 mm richiesti. La posa consegnata conserva tutte
le 121 firme DRC per tipo, severità, UUID e XY dopo refill e reload.
Conserva i 574 gruppi elettrici, le 289 aperture su 189 reti, le 917
coppie ereditate e le quattro coppie del selettore USB. I quattro
raccordi nuovi sono connessi alla sezione allargata. Restano identici
i poligoni di ritorno In1/In4 e i gruppi di tre vie GND vicine.

Il modello a sezioni rettangolari con rame interno da 15,2 µm a
20 °C stima 3,743 → 3,692 mΩ per il tratto (−1,36%), inclusa la
lunghezza aggiunta dalle diagonali. Caduta sotto carico e temperatura
restano da verificare sul prototipo. Chiusure candidate e adottate pari a zero.

## Riproduzione

Padre Git f817be7d, checkpoint LCSC verificato in evidence.json.
Il replay riusa KiCad 10.0.7, il replay MID-VERTICAL (500627bd)
e il verificatore Phoenix del selettore USB. Il candidato ricaricato
è in `refill-candidate/phy-joint.kicad_pcb` nella directory di output.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-lower-vertical-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
