# AON-3V3-FCU-WEST-STRAIGHT-MAC

Sul checkpoint LCSC `8718a38e`, allargamento del tratto F.Cu +3V3_AON
`584ada68-7c73-4808-8dab-f12d109ce972` da 0,20 a 0,30 mm per 0,50 mm,
fra (9,70; 14,50) e (9,20; 14,50) mm. Lunghezza complessiva 1,50 mm.
Estremi e spalle da 0,20 mm conservati. Il rame aggiunto rientra in
x9,05–9,85 y14,32–14,68 mm. Confrontando i PCB ricaricati dopo refill,
la sola differenza è nei tre segmenti del raccordo.

Il DRC conserva 121 firme per tipo, severità, UUID e posizione.
Restano 289 aperture su 189 reti e gli stessi 574 gruppi elettrici.
Verificate 917 coppie di layout e quattro del selettore USB. I tre
segmenti appartengono allo stesso gruppo +3V3_AON dei 21 pad elencati
nell'evidenza.

I piani In1 e In4 sono identici al padre e i gruppi delle quattro
vie GND più vicine restano invariati. Ogni piano copre 34 dei 2.121
campioni geometrici sotto la fascia allargata. Il riferimento locale è
discontinuo e l'impedenza di ritorno resta da qualificare.

Il modello a sezione rettangolare con rame da 35 µm a 20 °C stima
3,694 → 3,284 mΩ per il solo tratto (−11,1%). Caduta sotto carico,
transitori e temperatura restano da misurare. Zero chiusure candidate
e zero adottate.

## Riproduzione

Il replay adatta il controllo del lotto `f35edaf2` e riusa pcbnew,
kicad-cli e il verificatore USB del progetto. Eseguire dalla radice
del feature con KiCad 10 su macOS e le librerie footprint del progetto.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-straight-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è `run/refill-candidate/phy-joint.kicad_pcb`. Geometria
e UUID sono in [replay.py](replay.py). Hash, conteggi e misure CAD
sono in [evidence.json](evidence.json).
