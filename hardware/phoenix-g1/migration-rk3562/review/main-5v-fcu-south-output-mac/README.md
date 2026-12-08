# MAIN-5V-FCU-SOUTH-OUTPUT-MAC

Il tratto +5V_MAIN F.Cu `755bf348-3d76-4e19-a020-2c3b44c37dec` passa da
0,25 a 0,40 mm per 1,00 mm tra (54,00 / 33,52) e (53,00 / 33,52) mm.
Il rame allargato resta entro x52,80–54,20 e y33,32–33,72 mm.
Il confronto integrale fra padre e candidato salvati dopo refill
conferma che la larghezza di questo segmento è la sola differenza.
Il corridoio riservato dell'escape U1 ha motivato la scelta del tratto
alternativo.

Dopo ricarica KiCad conserva le 121 firme DRC per tipo, severità, UUID e
posizione, i 574 gruppi elettrici e le 289 aperture su 189 reti. Il ramo
mantiene la continuità con tutti i 26 pad del gruppo, inclusi U15.5,
U17.10–12 e U26.10–13. Passano le 917 verifiche di continuità pregresse
e le quattro del selettore USB. I piani In1/In4 sono identici e i gruppi
collegati alle due vie GND vicine sono conservati. Chiusure candidate
e adottate pari a zero.

Con rame esterno da 35 µm a 20 °C, la resistenza geometrica del tratto
scende da 1,9703 a 1,2314 mΩ (−37,5%) con il modello di sezione
rettangolare. Caduta sotto carico, temperatura e impedenza dei ritorni
restano da qualificare fisicamente.

## Riproduzione

Padre Git `58ea104e656abe5fe9c99af9ae68b9d4531e9c5c`. Il replay adatta
[il lotto SW-INLET](https://github.com/alpacx/phoenix/commit/74437f3f)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix. Due replay hanno
prodotto PCB ed evidenza identici byte per byte.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-south-output-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
