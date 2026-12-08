# AON-3V3-FCU-SOUTH-ELBOW-MAC

Sul checkpoint LCSC `8718a38e`, la sezione centrale della pista +3V3_AON
F.Cu `0be6c5c6-c5d2-41f2-a71f-2a1568d2106d` passa da 0,25 a 0,30 mm per
0,566 mm. L'asse della sezione è traslato di 35 µm lungo X, con due
raccordi orizzontali da 35 µm e gli estremi originali. Il rame aggiunto
resta entro x16,65–17,65 e y25,00–26,00 mm. La prova iniziale da 0,35 mm
sull'asse originale introduceva una violazione di clearance verso la via
USB_CC_ENABLE_N `a8c4a958-ad8d-4e4d-aab4-9273bcb70b8e`.

Dopo refill, salvataggio e ricarica, KiCad conserva tutte le 121 firme
DRC per tipo, gravità, UUID e posizione. Le 289 aperture sulle stesse
isole interessano 189 reti. Il replay verifica i 574 gruppi elettrici,
i 21 pad del ramo e la connessione dei cinque segmenti. Il PCB combinato
conserva 917 coppie del checkpoint e quattro del selettore USB.

I piani riempiti e le isole delle quattro vie GND più vicine restano
identici. In1 e In4 coprono ciascuno 2.121/2.121 campioni distribuiti lungo
la sezione allargata e attraverso la sua larghezza. La stima del replay
usa rame uniforme da 35 µm a 20 °C e passa da 2,508 a 2,460 mΩ
(−1,9%), includendo i 70 µm di lunghezza aggiunta.
La resistenza reale e la risposta transitoria restano da misurare.
Chiusure sul candidato 0, chiusure adottate 0.

## Riproduzione

Dal checkout del feature su macOS con KiCad 10.0.7. Il replay riusa pcbnew,
il DRC nativo, il controllo USB di Phoenix e il replay
AON-3V3-FCU-NW-ELBOW-MAC di `bb9df8b3`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-south-elbow-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno generato PCB ed evidenze byte per byte identici. Il PCB
è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli hash e i conteggi sono
in [evidence.json](evidence.json).
