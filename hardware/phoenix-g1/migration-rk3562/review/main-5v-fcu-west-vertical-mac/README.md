# MAIN-5V-FCU-WEST-VERTICAL-MAC

Su F.Cu il tratto +5V_MAIN b98f9c04-ed5e-4779-ad76-32ffb64263c1
conserva gli estremi (30,20 / 22,00) e (30,20 / 26,05) mm. Per
2,65 mm, fra y22,45 e y25,10, la larghezza passa da 0,30 a 0,60 mm
e l'asse passa da x30,20 a x30,25 mm. Due raccordi a 45° e le code
da 0,30 mm mantengono le giunzioni. Il delta rientra nella finestra
F.Cu x29,75–30,65 e y21,55–26,50 mm.

Le pose uniformi da 0,50 e 0,60 mm sono state provate sul rame
salvato. Entrambe introducono una violazione verso la via GND
0229d53b-6231-4fd0-9984-e1f86bca47cf a (29,52 / 25,75) mm, con
distanze rispettivamente di 0,130 e 0,080 mm contro 0,200 mm
richiesti. La posa con allargamento parziale supera questo vincolo.

Il candidato ricaricato conserva 121 firme DRC per tipo, severità,
UUID e XY, 574 gruppi elettrici, 289 aperture su 189 reti e 917
coppie pregresse più quattro del selettore USB. I quattro raccordi
nuovi appartengono al gruppo del tratto centrale. Il confronto
del PCB dopo refill e reload conferma poligoni In1/In4 identici e
continuità invariata nei gruppi di sette vie GND vicine. Il modello
a sezioni rettangolari con rame esterno da 35 µm a 20 °C stima
6,650 → 4,542 mΩ (−31,7%) per il tratto, inclusi i raccordi.
Caduta sotto carico e temperatura restano da verificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git 17b4d743 e checkpoint LCSC verificato in evidence.json.
Il replay deriva dal lotto MID-VERTICAL (500627bd) e usa KiCad 10.0.7
e il verificatore Phoenix del selettore USB. Il candidato ricaricato
è in `refill-candidate/phy-joint.kicad_pcb` nella directory di output.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-west-vertical-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
