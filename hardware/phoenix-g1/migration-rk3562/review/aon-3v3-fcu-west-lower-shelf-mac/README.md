# Riposa della sezione ovest +3V3_AON su F.Cu

Sul checkpoint LCSC `8718a38e`, il tratto
`adba67e6-05e0-4ab7-9cf9-ec5a1db4bd4e` conserva gli estremi
(10,30; 15,60) e (12,00; 15,60) mm. Da x10,90 a x11,55 mm la pista
passa da 0,20 a 0,28 mm e si sposta verso nord di 45 µm. I due
raccordi a 45° e le spalle sono larghi 0,20 mm. La modifica resta
nella finestra prenotata x10,55–11,75 e y15,38–15,82 mm.

La prima posa, spostata di 35 µm verso sud, ha introdotto tre
violazioni di distanza verso gli oggetti presso (10,60; 16,00)
e (11,40; 16,00) mm. La seconda, spostata di 35 µm verso nord,
ha lasciato una violazione presso (10,60; 16,00) mm. La posa
consegnata accorcia la sezione larga sul lato ovest e aumenta lo
spostamento verso nord.

Dopo il riempimento e la riapertura del PCB, KiCad ritrova le stesse
121 firme DRC per tipo, severità, UUID e XY. Le stesse 289 coppie
di isole restano aperte su 189 reti. Il candidato conserva i 574
gruppi elettrici e verifica 917 coppie del layout più quattro del
selettore USB. I cinque segmenti appartengono al gruppo originario.
Le quattro vie GND vicine conservano la connettività, i poligoni di
massa coincidono e ciascuno dei due piani In1 e In4 copre 2.121
campioni su 2.121 sotto la sezione allargata.

Per il solo tratto modificato, la stima DC con rame uniforme da 35 µm
a 20 °C passa da 4,187 a 3,821 mΩ (−8,73%). La stima esclude
raccordi di sezione, transitori e riscaldamento. La qualifica sul
banco rimane aperta. Chiusure candidate e adottate pari a zero.

## Riproduzione

Il replay adatta quello di `7489761b` e riusa pcbnew, il DRC nativo
e la verifica USB esistente. Da un checkout completo del feature con
KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-lower-shelf-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay indipendenti generano PCB identici byte per byte.
Il candidato è in `run/refill-candidate/` e il suo SHA-256 è
registrato in `evidence.json`.
