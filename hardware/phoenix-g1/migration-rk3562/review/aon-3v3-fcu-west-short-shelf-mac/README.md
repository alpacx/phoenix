# Riposa del tratto corto +3V3_AON su F.Cu

Sul checkpoint LCSC `8718a38e`, il segmento
`56940b31-3b0a-4088-94cd-6afb0a6b2ebd` conserva gli estremi
(10,00; 14,50) e (9,20; 14,50) mm. Fra x9,76 e x9,44 mm il rame
passa da 0,20 a 0,26 mm e si sposta verso nord di 35 µm.
Le spalle e i raccordi a 45° restano a 0,20 mm.

Dopo il riempimento e la riapertura, KiCad conserva le 121 firme
DRC per tipo, severità, UUID e XY, i 574 gruppi elettrici e le
stesse 289 coppie di isole aperte su 189 reti. Il candidato conserva
le 917 coppie del layout e le quattro del selettore USB. Tutti i
segmenti nuovi appartengono al gruppo originario.

I poligoni di massa In1/In4 coincidono e le quattro vie GND vicine
conservano la connettività. Il campionamento sotto il tratto centrale
ritrova 411/2.121 punti coperti per piano sul padre e 439/2.121 sul
candidato, ciascuno sulla propria larghezza. La copertura resta
parziale e il campionamento descrive la geometria del riferimento.

Per il segmento completo, il modello DC con rame uniforme da 35 µm
a 20 °C stima 1,970 → 1,860 mΩ (−5,6%), includendo l'aumento di
lunghezza da 0,800 a 0,829 mm. La stima esclude gli effetti dei
raccordi di sezione, i transitori e la temperatura in esercizio.
La qualifica al banco resta aperta. Zero chiusure candidate e adottate.

## Riproduzione

Il replay adatta quello di `7bb93070` e riusa pcbnew, il DRC nativo
e la verifica USB esistente. Da un checkout completo della feature
con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-short-shelf-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay indipendenti generano PCB identici byte per byte.
Il candidato è in `run/refill-candidate/` e il suo SHA-256 è
registrato in `evidence.json`.
