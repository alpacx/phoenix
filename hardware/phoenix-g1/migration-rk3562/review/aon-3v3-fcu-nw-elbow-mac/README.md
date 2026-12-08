# AON-3V3-FCU-NW-ELBOW-MAC

Sul checkpoint LCSC `8718a38e`, allargata la sezione centrale del tratto
+3V3_AON su F.Cu `718b3c49-a4e6-4450-a23c-998e5e700b7d` da 0,25 a
0,35 mm fra (5,03; 3,83) e (5,37; 4,17) mm, per 0,481 mm.
L'asse originale e i raccordi terminali da 0,25 mm sono conservati.
Il perimetro del rame aggiunto è entro x4,85–5,55 e y3,65–4,35 mm.

Dopo refill, salvataggio e ricarica con KiCad 10.0.7, il replay verifica
121 firme DRC per tipo, gravità, UUID e posizione, zero regressioni,
289 aperture sulle stesse isole e 189 reti aperte. I 574 gruppi elettrici
restano identici. Le tre sezioni della pista sono connesse fra loro e
conservano i 21 pad del ramo. Il PCB combinato col selettore USB conserva
917 coppie del checkpoint e quattro del selettore.

La geometria riempita dei piani è identica. Le quattro vie GND più vicine
conservano le rispettive isole. In1 e In4 coprono ciascuno 2.121/2.121
campioni distribuiti lungo e attraverso la parte allargata.

Il modello di striscia a 20 °C con rame uniforme da 35 µm stima
2,508 → 2,237 mΩ sul tratto di 1,273 mm, pari a −10,8%.
La resistenza e la risposta transitoria sul prototipo restano da misurare.
Chiusure sul candidato 0, chiusure adottate 0.

## Riproduzione

Dal checkout completo del feature su macOS. Il replay riusa pcbnew e
il DRC nativo di KiCad, il controllo USB di Phoenix e il replay
AON-3V3-FCU-SW-DROP-MAC di `1908771c`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-nw-elbow-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno generato PCB ed evidenze identici byte per byte.
Il PCB è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli hash completi e
i conteggi sono in [evidence.json](evidence.json).
