# Riposa del ramo sud +3V3_AON su F.Cu

Sul checkpoint LCSC `8718a38e`, la variante sostituisce il segmento
`c9d39b2a-b8b0-4432-9979-e605610648d3` fra (17,600; 23,400) e
(17,600; 25,050) mm con cinque segmenti. La sezione centrale fra
(17,630; 23,950) e (17,630; 24,580) mm passa da 0,25 a 0,35 mm
e si sposta di 30 µm lungo +X. I raccordi mantengono gli estremi
originari e la larghezza di 0,25 mm.

La lunghezza totale passa da 1,650 a 1,675 mm. Con rame uniforme da
35 µm a 20 °C, la resistenza geometrica stimata del tratto passa
da 3,251 a 2,945 mΩ (−9,4%). Caduta sotto carico e temperatura
restano da misurare.

Dopo refill e ricarica, il confronto conserva 121 firme DRC per tipo,
gravità, UUID e XY, 289 aperture fra le stesse isole su 189 reti e
574 gruppi elettrici, inclusi i 21 pad sul ramo editato. Il selettore
conferma 917 coppie del layout e quattro USB. I piani riempiti e le
isole delle quattro vie GND vicine coincidono. In1 e In4 coprono ciascuno
2.121 campioni su 2.121 della nuova sezione. La posa con sezione allargata
di 0,710 mm perdeva un campione per piano ed è stata accorciata a 0,630 mm.
Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta quello di `4ec5b5f8` e riusa pcbnew, il DRC nativo e
le verifiche USB esistenti. Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-south-rise-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno restituito PCB ed evidenza identici byte per byte.
Il PCB candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash e conteggi sono in [evidence.json](evidence.json).
