# MAIN-5V-FCU-SW-INLET-MAC

Il segmento +5V_MAIN F.Cu `fb603fc9-3a69-44d0-bd5b-18d0ba00772a`,
lungo 0,283454 mm, passa da 0,25 a 0,32 mm. Gli estremi restano
(6,950 / 32,250) e (7,2068 / 32,370) mm. L'inviluppo del rame è
x6,790–7,3668 e y32,090–32,530 mm. Il confronto integrale dopo refill
conferma che la larghezza di questo segmento è la sola differenza.
La prova a 0,40 mm ha prodotto una violazione di clearance verso U15.6
(USB_POWER_FAULT_N, UUID `844e8206-3fd4-47f5-966f-e20d67d38969`).
KiCad ha riportato 0,175 mm a fronte di 0,200 mm richiesti. A parità
di asse il raggio minore di 0,040 mm lascia 0,215 mm di distanza geometrica
dallo stesso pad.

Dopo ricarica restano 121 firme DRC per tipo, severità, UUID e posizione,
574 gruppi elettrici e 289 coppie aperte su 189 reti. Il segmento conserva
la continuità verso U15.5 e gli altri 25 pad elencati nell'evidenza.
Passano 917 verifiche di continuità pregresse e quattro del selettore USB.
I piani In1/In4 sono identici e le due vie GND vicine conservano i propri
gruppi. Chiusure nette candidate e adottate pari a zero.

Con rame esterno da 35 µm a 20 °C, la resistenza geometrica del solo
segmento scende da 0,5585 a 0,4363 mΩ (−21,9%). La stima usa una sezione
rettangolare uniforme. Caduta sotto carico, temperatura e impedenza dei
ritorni restano da qualificare fisicamente.

## Riproduzione

Padre Git `9b4a9b96a0e9c32f2a7b42908c15ce06ec8b3e4d`. Il replay adatta
[il lotto FAR-SW](https://github.com/alpacx/phoenix/commit/d2af1d89be4c6c3925865cb4f20a5a2dd73d8f38)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix. Due replay hanno prodotto
PCB ed evidenza identici byte per byte. Per ripetere la prova respinta,
usare una copia di replay.py con WIDTH a 0,40 mm e leggere il DRC emesso
prima dell'asserzione.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-sw-inlet-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
