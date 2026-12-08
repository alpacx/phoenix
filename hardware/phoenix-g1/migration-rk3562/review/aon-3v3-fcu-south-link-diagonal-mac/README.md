# Diagonale sud +3V3_AON su F.Cu

Il candidato parte dal checkpoint LCSC `8718a38e`. Sostituisce il segmento
`12a910af-7d17-4fa7-a139-4975744d7482` con cinque tratti a estremi fissi.
La sezione centrale passa da 0,25 a 0,35 mm per 0,311 mm e si sposta
di 17,7 µm in direzione normale. Due raccordi a 45° e le spalle
mantengono 0,25 mm. Il perimetro del rame modificato è x17,03–17,64,
y22,83–23,53 mm.

La resistenza DC stimata scende da 1,672 a 1,526 mΩ (−8,75%), con rame
uniforme da 35 µm a 20 °C. La lunghezza passa da 0,849 a 0,863 mm.
Il modello esclude resistenza di transizione, transitori e riscaldamento.

Dopo refill e ricarica, KiCad confronta 121 firme DRC per tipo, severità,
UUID e posizione e conserva le 289 aperture fra isole su 189 reti e
i 574 gruppi elettrici. Verifica 917 coppie del layout e quattro del
selettore USB. Le quattro vie GND vicine conservano la connettività,
i poligoni riempiti coincidono e ciascun piano In1 e In4 copre 2.121
campioni su 2.121. Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta il controllo del lotto `057ed584` e riusa pcbnew,
il DRC nativo e la verifica USB del progetto. Da un checkout completo
del feature, con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-south-link-diagonal-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il PCB ricaricato si trova in `run/refill-candidate/`. Due replay
indipendenti sullo stesso checkpoint generano lo stesso hash,
registrato in `evidence.json`. Le verifiche sono CAD e la resistenza
è una stima. La qualifica elettrica sul banco rimane aperta.
