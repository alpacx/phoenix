# Riposa del ramo +3V3_AON sul diagonale sud-ovest

Sul checkpoint LCSC `8718a38e`, il candidato modifica il solo segmento F.Cu
`4ee66670-a9b6-49b3-9114-1bac3c580dc8` fra (4,700; 28,950) e
(6,050; 27,600) mm. Il diagonale centrale si sposta di 56,6 µm verso
X e Y decrescenti in direzione normale e si allarga da 0,20 a 0,30 mm
per 0,679 mm. Due raccordi da 0,20 mm lo riportano all'asse originario.
Le prime due pose da 0,30 mm hanno dato una violazione di clearance
verso la via GND `46106e65-4afb-442e-925b-03fdfa7d3208` a
(5,800; 28,600) mm. Il secondo tentativo lasciava 0,1695 mm dei 0,20 mm
richiesti. La terza posa supera il controllo.

La lunghezza totale passa da 1,909 a 2,024 mm. Nel modello a 20 °C con
rame uniforme da 35 µm la resistenza geometrica del tratto passa da
4,702 a 4,428 mΩ (−5,8%). Resistenza fisica e risposta ai transitori
restano da misurare.

Dopo refill e ricarica restano 121 firme DRC identiche per tipo, gravità,
UUID e XY, e 289 aperture fra le stesse isole su 189 reti. Il confronto
conserva 574 gruppi elettrici e 21 pad sul ramo editato. Il PCB con il
selettore USB verifica 917 coppie di layout e quattro USB. I piani
riempiti e le isole delle quattro vie GND vicine coincidono. In1 e In4
coprono ciascuno 2.121 campioni su 2.121 della nuova sezione. Chiusure
candidate 0, adottate 0.

## Riproduzione

Il replay adatta il controllo del lotto `9d1e1708` e riusa pcbnew,
il DRC nativo e la verifica USB di Phoenix. Da root, con KiCad 10.0.7
su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-sw-slope-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno restituito PCB ed evidenza identici byte per byte.
Il PCB è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli hash e
i conteggi sono in [evidence.json](evidence.json).
