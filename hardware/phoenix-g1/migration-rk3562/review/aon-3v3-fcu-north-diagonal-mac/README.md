# Riposa della diagonale nord +3V3_AON su F.Cu

Sul checkpoint LCSC `8718a38e`, la variante sostituisce il segmento
`a88e192c-a73f-45c5-936c-7490ce9bd9ad` da (7,750; 1,950) a
(8,350; 2,550) mm con cinque segmenti. La sezione centrale passa da
0,20 a 0,30 mm per 0,481 mm e si sposta di 28,3 µm verso sud-ovest
nel sistema XY del PCB (−20 µm in x, +20 µm in y).
I raccordi mantengono gli estremi originali e la larghezza di 0,20 mm.

La lunghezza totale passa da 0,849 a 0,905 mm. Con rame uniforme da
35 µm a 20 °C, la resistenza geometrica stimata del tratto passa da
2,090 a 1,834 mΩ (−12,2%). Caduta sotto carico e temperatura restano
da misurare.

Dopo refill e ricarica, il confronto conserva 121 firme DRC per tipo,
gravità, UUID e XY, 289 aperture fra le stesse isole su 189 reti e
574 gruppi elettrici, inclusi i 21 pad sul ramo editato. Il selettore
conferma 917 coppie del layout e quattro USB. I piani riempiti e le
isole delle quattro vie GND vicine coincidono. In1 e In4 coprono ciascuno
2.121 campioni su 2.121 della nuova sezione. Chiusure candidate e
adottate pari a zero.

## Riproduzione

Il replay adatta quello di `ef9fa21d` e riusa pcbnew, il DRC nativo e
le verifiche USB esistenti. Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-north-diagonal-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno restituito PCB ed evidenza identici byte per byte.
Il PCB candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash e conteggi sono in [evidence.json](evidence.json).
