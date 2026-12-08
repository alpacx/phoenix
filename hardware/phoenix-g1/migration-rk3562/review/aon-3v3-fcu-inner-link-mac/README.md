# +3V3_AON su F.Cu, raccordo interno

Sul checkpoint LCSC 8718a38e il segmento f6771a92-dac9-4194-a212-ff1c982cb9f3
è sostituito da cinque tratti. Gli estremi restano a (13,40; 17,00) e
(11,55; 15,15) mm. Il tratto centrale da (12,66; 16,24) a (12,28; 15,86)
è largo 0,24 mm per 0,5374 mm, con asse disassato di circa 14 µm.
Gli altri quattro tratti mantengono 0,20 mm. La modifica resta nella
finestra x12,05–12,88 y15,65–16,48 mm. Fori e piazzamenti sono fissi.

Due replay con KiCad 10.0.7 producono PCB ed evidenza identici. Dopo refill
e reload si conservano le 121 firme DRC per tipo, severità, UUID e posizione,
574 gruppi elettrici e le stesse 289 aperture su 189 reti. Verificate le
917 coppie del checkpoint, 4 USB e la continuità dei nuovi tratti al ramo.
I quattro ritorni GND vicini conservano la continuità. In1 e In4 sono
identici dopo refill e coprono tutti i 2.121 punti campionati per strato.

Con rame esterno di 35 µm a 20 °C, la resistenza geometrica del tratto
passa da 6,444 a 6,227 mΩ, circa −3,4%. Il modello trascura la
concentrazione di corrente nei raccordi. Qualifica PI, termica e
misure su scheda restano aperte. Zero chiusure candidate e adottate.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-inner-link-mac
scratch=$(mktemp -d)
PATH="$k/MacOS:$PATH" "$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Per un worktree sparso, impostare `PHOENIX_CAD_LAYOUT` alla directory
`experiments/phy-power-parallel` di un checkout con lo stesso checkpoint.
Il PCB candidato è in `$scratch/run/refill-candidate/phy-joint.kicad_pcb`.
Il replay adatta il lotto west upper diagonal e riusa KiCad e le verifiche
Phoenix, compreso il selettore USB.
