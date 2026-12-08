# +3V3_AON sul raccordo sud-ovest

Candidato sul checkpoint LCSC `8718a38e`, nel perimetro F.Cu x 7,77–8,43 mm
e y 25,00–25,40 mm. Il solo segmento `c00eaed3-c3ff-4158-832a-ad324cb4725e`
è sostituito da cinque tratti con gli stessi estremi. Due raccordi a 45°
spostano di 30 µm verso +Y la sezione centrale lunga 0,300 mm, allargata
da 0,20 a 0,28 mm. Le spalle e i raccordi mantengono 0,20 mm.

La stima DC a 20 °C con rame uniforme da 35 µm passa da 1,970 a 1,820 mΩ
sull'intero raccordo (−7,6%). La lunghezza passa da 0,800 a 0,825 mm.
Restano da misurare la caduta sotto carico e la risposta ai transitori del rail.

Dopo riempimento e ricarica, il DRC conserva le 121 firme per tipo,
severità, UUID e posizione. Restano 289 aperture su 189 reti e sono
conservate le stesse coppie di isole aperte e tutti i 574 gruppi elettrici.
La copia con selettore USB verifica 917 coppie del layout e quattro del
selettore. La connettività delle quattro vie GND più vicine resta identica.
I poligoni riempiti dei piani sono identici e In1 e In4 coprono ciascuno
2.121 campioni della nuova sezione. Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta il controllo del lotto `83ea0288` e riusa pcbnew, il DRC
nativo e la verifica USB esistente. Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-sw-crosslink-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno prodotto PCB ed evidenza identici byte per byte.
Il candidato è in `run/refill-candidate/phy-joint.kicad_pcb`. Hash e misure
sono in [evidence.json](evidence.json).
