# MAIN-5V-BCU-WEST-ELBOW-MAC

Su B.Cu, i due segmenti +5V_MAIN dal punto (14,82; 30,70) mm al via
(16,30; 31,30) mm passano da 0,30 a 0,55 mm per 1,729 mm complessivi.
Assi ed estremi sono fissi. Il confronto integrale fra padre e candidato
dopo refill identifica come unica modifica le due larghezze e conferma
la stessa geometria dei piani In1 e In4.

Il PCB ricaricato conserva 121 firme DRC confrontate per tipo, severità,
UUID e posizione, 289 aperture su 189 reti e tutti i 574 gruppi elettrici.
Entrambi i segmenti appartengono al gruppo +5V_MAIN con 26 pad, incluso
TP3.1. Sono conservate le connessioni delle due vie GND vicine. Passano
917 controlli di layout e quattro controlli sulla copia con selettore USB.
Chiusure candidate e adottate pari a zero.

Con rame esterno da 35 µm e resistività a 20 °C, la resistenza geometrica
stimata del tratto scende da 2,838 a 1,548 mΩ (−45,5%). Il modello non
include fori, giunzioni o percorsi in parallelo. Restano da verificare
caduta sotto carico, temperatura e impedenza dei ritorni.

## Riproduzione

Padre Git `e15b990c0ae8d69ad180bc8afbed344355f855d4`. Il replay adatta
[la prova del ramo ovest F.Cu](https://github.com/alpacx/phoenix/tree/eb19d9bb7340cb23b7df5b52bfe6f5e315455a68/hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-west-spur-mac)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix. Hash del padre e del
candidato ed esiti attesi in `evidence.json`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-west-elbow-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
