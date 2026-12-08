# MAIN-5V-IN3-LOWER-LINK-MAC

Su In3.Cu, il tratto +5V_MAIN `a5529ae0-96a3-4f3b-904b-afff811a273d`
si allarga da 1,00 a 1,15 mm per 0,30 mm lungo x53,50, fra y29,25 e
29,55 mm. Il confronto integrale dei PCB dopo refill e ricarica
circoscrive il delta al tratto e ai due raccordi collineari.

Con 1,40 mm fra y28,70 e 29,45 il DRC ha misurato clearance di
0,1900 mm verso la via +3V3_PHY `4f4bd44b-7340-4aa8-996d-6ad96accb146`
a (54,615001; 28,96) e 0,0250 mm verso la via GND
`d948b1a0-6885-4283-a35a-456b7bbc1cd0` a (52,55; 28,80).
Con 1,15 mm da y29,10 a 29,45 la clearance verso GND era ancora
0,1962 mm contro i 0,2000 mm richiesti. Le due prove si ripetono
impostando WIDTH, FIRST e LAST nel replay ai valori indicati.

Il candidato conserva 121 firme DRC per tipo, severità, UUID e XY,
917 coppie di layout, quattro del selettore USB, 574 gruppi elettrici e
289 aperture su 189 reti. I nuovi raccordi sono continui con il tratto
modificato. Cinque vie GND vicine conservano i rispettivi gruppi e
la geometria dei piani di ritorno resta identica dopo refill.
Chiusure candidate e adottate pari a zero.

Nel modello rettangolare con rame interno da 15,2 µm a 20 °C, la
resistenza del tratto da 1,05 mm passa da 1,191 a 1,147 mΩ (−3,73%).
Caduta sotto carico e temperatura richiedono misure sul prototipo.

## Riproduzione

Padre Git `3c9e1c3d`, checkpoint LCSC `8718a38e`. Il replay adatta
quello di CENTRAL-SPAN (`9bc95121`) e riusa KiCad 10.0.7 per DRC,
refill e connettività, oltre ai controlli Phoenix del selettore USB.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-lower-link-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
