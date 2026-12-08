# AON-3V3-FCU-WEST-UPPER-CROSSBAR-MAC

Su copia del checkpoint LCSC, il segmento +3V3_AON F.Cu
`470d7f7c-8b1d-4a66-84c8-edacc1f9c8c7` mantiene gli estremi
(14,80; 17,00) e (16,15; 17,00) mm. Tra x15,40 e x15,90 mm
la larghezza passa da 0,20 a 0,32 mm. Le spalle restano da
0,20 mm e la lunghezza totale resta di 1,35 mm.

Dopo refill e ricarica, KiCad conserva le 121 firme DRC per tipo,
severità, UUID e posizione. Le 289 aperture su 189 reti conservano
le stesse coppie di isole. Sono verificate 917 coppie di layout
e quattro del selettore USB. Il nuovo rame appartiene allo stesso
gruppo di 21 pad. Tutti gli oggetti estranei ai tre segmenti del
delta, compresi i piani riempiti, coincidono byte per byte.
In1 e In4 coprono ciascuno 2.121 campioni della fascia allargata.
Le quattro vie GND più vicine conservano i rispettivi gruppi.

La resistenza stimata del tratto scende da 3,325 a 2,863 mΩ
(−13,9%) nel modello a striscia di rame da 35 µm a 20 °C.
Caduta sotto carico e comportamento termico restano da misurare.
Chiusure candidate 0, chiusure adottate 0.

## Riproduzione

Il replay adatta il lotto AON-3V3-FCU-WEST-CROSSBAR-MAC
(`eb5b5ae8`) e riusa pcbnew, kicad-cli e il verificatore USB
del progetto. Dalla radice del feature con KiCad 10 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-upper-crossbar-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è `run/refill-candidate/phy-joint.kicad_pcb`.
Geometria e UUID sono in [replay.py](replay.py). Hash e misure
sono in [evidence.json](evidence.json).
