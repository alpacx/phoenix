# Riposa +3V3_AON sul ramo nord-ovest

Sul checkpoint LCSC `8718a38e`, il tratto F.Cu
`33f96844-c4a0-4a2f-8c28-d046678eb82f` va da (4,750; 2,550) a
(4,750; 3,550) mm. Il candidato conserva gli estremi, sposta l’asse
centrale di 40 µm verso ovest e allarga a 0,35 mm i 0,250 mm tra
(4,710; 2,920) e (4,710; 3,170). Due raccordi a 45° mantengono
la larghezza originaria di 0,25 mm.

Le pose con asse a x4,770 e x4,730 mm davano rispettivamente 0,1588 e
0,1984 mm di distanza da U12.4, con minimo DRC di 0,2000 mm.
La posa a x4,710 supera il DRC. Nel modello di rame uniforme da 35 µm
a 20 °C, la resistenza geometrica del tratto passa da 1,970 a 1,895 mΩ
(−3,8%). Caduta sotto carico e temperatura restano da misurare.

Due replay danno lo stesso PCB e la stessa evidenza byte per byte.
Dopo refill e ricarica, 121 firme DRC per UUID e XY, 289 aperture fra
le stesse isole su 189 reti, 574 gruppi elettrici e i 21 pad del ramo
sono conservati. Il selettore verifica 917 coppie di layout e quattro
USB. I piani GND In1/In4 coincidono e ciascuno copre tutti i 2.121
campioni della sezione allargata. Le quattro isole delle vie GND vicine
coincidono. Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta quello di `10f603c0` e riusa pcbnew, il DRC nativo e
le verifiche USB del progetto. Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-nw-stem-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash completo e misure sono in [evidence.json](evidence.json).
