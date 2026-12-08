# MAIN-5V-FCU-WEST-SPUR-MAC

Su +5V_MAIN F.Cu, a x15,40 mm, la larghezza passa da 0,25 a 0,40 mm
fra y29,75 e y30,50 mm. Il terminale fra y30,50 e y30,75 mm conserva
0,25 mm. Il nuovo segmento terminale continua a appartenere al gruppo
+5V_MAIN già connesso a 26 pad, compreso TP3.1. Il confronto integrale
dopo refill limita le modifiche a questi segmenti e conferma che i
piani di massa conservano la stessa geometria.

Due prove native di allargamento integrale hanno aggiunto tre errori di
clearance a 0,50 mm e uno a 0,40 mm. L'errore residuo a 0,40 mm
coinvolgeva il rame `d27aadcd-43c7-41c8-a0f9-ab71bd580fee` presso
(15,40 / 31,25) mm. Il terminale stretto risolve l'interferenza.

Dopo ricarica sono conservate 121 firme DRC per tipo, severità, UUID e
posizione, 574 gruppi elettrici, 289 aperture su 189 reti e la
connettività delle due vie GND vicine. Passano 917 verifiche pregresse
e quattro del selettore USB. Chiusure candidate e adottate pari a zero.

Per rame esterno da 35 µm a 20 °C, la stima del millimetro modificato
passa da 1,9703 a 1,4161 mΩ con un modello di sezioni rettangolari
in serie. Caduta sotto carico, temperatura e impedenza dei ritorni
restano da qualificare fisicamente.

## Riproduzione

Padre Git `dd4c6ca574d850d71f249803ea1b27f3036b728a`. Il replay adatta
[il lotto SOUTH-OUTPUT](https://github.com/alpacx/phoenix/commit/b9474929)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-west-spur-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
