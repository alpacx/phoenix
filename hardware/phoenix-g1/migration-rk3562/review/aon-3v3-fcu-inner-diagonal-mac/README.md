# Raccordo diagonale interno +3V3_AON

Sul checkpoint LCSC `8718a38e`, il segmento F.Cu
`3b15e5f8-c6b6-4f5a-bc96-1ae7dcc2f3c7` è sostituito da cinque tratti
con gli stessi estremi. La sezione centrale di 0,566 mm passa da 0,20 a
0,26 mm e si sposta di 42 µm in direzione normale. I raccordi a 45°
e le spalle mantengono 0,20 mm.

La resistenza DC stimata a 20 °C con rame uniforme da 35 µm scende
da 3,483 a 3,248 mΩ (−6,7%) mentre la lunghezza sale da 1,414 a
1,449 mm. La stima esclude la resistenza di transizione, i transitori
e il riscaldamento sotto carico.

Dopo refill e ricarica, KiCad conserva le 121 firme DRC per tipo,
severità, UUID e posizione, tutte le 289 coppie di isole aperte su 189
reti e i 574 gruppi elettrici. La copia con selettore USB verifica 917
coppie del layout e quattro del selettore. I poligoni riempiti dei piani
sono identici, In1 e In4 coprono ciascuno 2.121 campioni della nuova
sezione e le quattro vie GND più vicine conservano la connettività.
Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta il lotto `ea7fde9c` e riusa pcbnew, il DRC nativo
e la verifica USB esistente. Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-inner-diagonal-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno prodotto PCB ed evidenza identici byte per byte.
Il PCB candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash e misure in [evidence.json](evidence.json).
