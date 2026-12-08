# Riposa +3V3_AON sul raccordo diagonale nord-ovest

Sul checkpoint LCSC `8718a38e`, il candidato divide il tratto F.Cu
`bcc64202-7d98-4812-a56c-072396a0c22a` tra (4,85; 6,55) e (5,65; 5,75) mm.
La sezione tra (5,12; 6,32) e (5,43; 6,01) mm è larga 0,28 mm per
0,438 mm. Il suo asse è traslato di 28,3 µm verso sud-est. I raccordi
e i tratti agli estremi conservano la larghezza di 0,20 mm.
Il confronto dei PCB ricaricati verifica che tutte le altre geometrie,
incluse le zone GND riempite, coincidano.

La resistenza geometrica del tratto completo scende da 2,786 a
2,498 mΩ (−10,4%) nel modello con rame uniforme da 35 µm a 20 °C.
La caduta sotto carico e la temperatura richiedono misure fisiche.

Dopo refill e ricarica, tutte le 121 firme DRC per UUID e posizione
coincidono. Restano 289 aperture tra le stesse isole su 189 reti.
Il confronto conserva 574 gruppi elettrici e i 21 pad del ramo.
Le cinque sezioni candidate risultano connesse. Il selettore verifica
917 coppie del layout e quattro coppie USB. Le quattro isole delle vie
GND vicine coincidono e ciascuno dei piani In1 e In4 copre tutti i 2.121
campioni della sezione allargata. Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta il controllo già usato per il raccordo nord-ovest in
`4c3a746e`, con pcbnew, DRC nativo e audit USB del progetto. Il controllo
per UUID e posizione esamina il PCB effettivamente posato e ricaricato.
Dalla root con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-nw-feed-diagonal-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno prodotto PCB ed evidenza identici byte per byte.
Il candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Hash completo e misure in [evidence.json](evidence.json).
