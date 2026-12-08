# Riposa della diagonale sud-ovest +3V3_AON su F.Cu

Sul checkpoint LCSC `8718a38e`, il candidato sostituisce il solo tratto
`66ca3ae9-b987-4b51-89ee-201d0de3115e` tra (8,650; 24,700) e
(9,350; 24,000) mm con cinque segmenti. La sezione centrale passa a
0,30 mm per 0,622 mm e si sposta di 28,3 µm in direzione normale.
Gli estremi e la larghezza di 0,20 mm dei raccordi sono conservati.
Il confronto del PCB dopo refill e reload conferma che il delta è
limitato ai segmenti previsti.

La lunghezza totale passa da 0,990 a 1,047 mm. La resistenza geometrica
stimata del tratto passa da 2,438 a 2,067 mΩ (−15,2%) con rame uniforme
da 35 µm a 20 °C. Caduta sotto carico, temperatura e risposta ai
transitori restano da qualificare.

Dopo refill e ricarica, 121 firme DRC coincidono per tipo, gravità,
UUID e XY. Restano 289 aperture fra le stesse isole su 189 reti.
Sono conservati 574 gruppi elettrici, inclusi i 21 pad sul ramo editato.
La copia con il selettore verifica 917 coppie del layout e quattro USB.
Coincidono i piani riempiti e le isole delle quattro vie GND vicine.
In1 e In4 coprono ciascuno 2.121 campioni su 2.121 della nuova sezione.
Zero chiusure topologiche candidate e zero adottate.

## Riproduzione

Il replay adatta il controllo del lotto `b6bb0ee5` e riusa pcbnew,
il DRC nativo e la verifica USB esistente. Dalla root con KiCad 10.0.7
su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-sw-incline-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno restituito PCB ed evidenza identici byte per byte.
Il PCB candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash e conteggi sono in [evidence.json](evidence.json).
