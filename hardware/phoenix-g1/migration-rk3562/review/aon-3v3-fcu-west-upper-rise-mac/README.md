# AON-3V3-FCU-WEST-UPPER-RISE-MAC

Sul checkpoint LCSC, il tratto +3V3_AON F.Cu
`33db89d3-d592-4234-bacb-07d4ae299c27` conserva gli estremi
(16,75; 17,75) e (16,75; 16,50) mm. Lungo 0,38 mm fra y17,30
e y16,92, la larghezza passa da 0,25 a 0,30 mm. Le spalle
restano da 0,25 mm e la lunghezza totale resta di 1,25 mm.
La variazione di rame ricade entro x16,55–16,95 e y16,75–17,47 mm.

Dopo refill e ricarica, KiCad conserva le 121 firme DRC per tipo,
severità, UUID e posizione, 289 aperture su 189 reti e gli stessi
gruppi di pad e rame. Il selettore USB combinato verifica 917 coppie
di layout e quattro proprie. Il confronto integrale, esclusi i tre
segmenti del delta, conserva gli altri oggetti e i piani riempiti.
In1 e In4 coprono ciascuno 2.121 campioni della fascia allargata.
Le quattro vie GND più vicine conservano i rispettivi gruppi.

La resistenza stimata del solo tratto scende da 2,463 a 2,338 mΩ
(−5,1%) con rame esterno da 35 µm a 20 °C. Caduta sotto carico,
transitori e temperatura restano da qualificare. Chiusure candidate 0,
chiusure adottate 0.

## Riproduzione

Il replay adatta il controllo del lotto `0763bd34` e riusa pcbnew,
kicad-cli e il verificatore USB del progetto. Eseguire dalla radice
del feature con KiCad 10 su macOS e le librerie footprint del progetto.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-upper-rise-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è `run/refill-candidate/phy-joint.kicad_pcb`.
Geometria e UUID sono in [replay.py](replay.py).
Hash, conteggi e misure CAD sono in [evidence.json](evidence.json).
