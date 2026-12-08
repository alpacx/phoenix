# MAIN-5V-BCU-NE-INLET-MAC

Sul checkpoint LCSC, il tratto +5V_MAIN B.Cu da (77,95; 6,25) a
(78,25; 6,55) mm conserva asse ed estremi. La posa mantiene 0,30 mm fino
a (78,10; 6,40) e passa a 0,50 mm per i successivi 0,212 mm.
Le prove a larghezza uniforme 0,40 e 0,50 mm davano rispettivamente
0,1528 e 0,1028 mm di clearance verso EXP_GPIO0
`b74bd4d0-8144-4044-90bb-525e8527e631`, a fronte di 0,20 mm richiesti.

Dopo refill e reload, il confronto integrale del PCB mostra soltanto il
segmento originale accorciato e il nuovo segmento allargato. I piani
In1/In4 sono identici. Il nuovo segmento appartiene allo stesso gruppo
+5V_MAIN di TP3.1 e degli altri 25 pad. Conservati i due ritorni GND
locali, 574 gruppi elettrici, 121 firme DRC per tipo, severità, UUID e XY,
917 coppie e quattro controlli del selettore USB. Restano 289 aperture
su 189 reti, con le stesse coppie di isole. Zero chiusure candidate o
adottate.

Stima del tratto complessivo a 20 °C con rame esterno da 35 µm:
0,697 → 0,557 mΩ, circa −20%. Caduta sotto carico, temperatura e impedenza
dei ritorni restano da misurare.

## Riproduzione

Padre Git `17dacd9270c631094dc1f1c27f25d2ba9712cb00`. Il replay adatta
[la verifica del gomito ovest](https://github.com/alpacx/phoenix/tree/da97fdc43f5481fa6a66f34712a54b2220ea2a12/hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-west-elbow-mac)
e riusa KiCad 10.0.7 ARM64 e l’audit USB Phoenix. Gli hash attesi sono
in `evidence.json`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-ne-inlet-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
