# MAIN-5V-FCU-WEST-UPPER-MAC

Su F.Cu il tratto +5V_MAIN `244fc314-5b36-42ae-850a-0760bdbb8f11`,
lungo 1,05 mm e largo 0,50 mm, è sostituito da due raccordi
a 45° larghi 0,50 mm e un tratto centrale da 0,65 mm lungo 0,83 mm,
spostato di 0,11 mm verso est. Gli estremi restano (16,300 / 30,250)
e (16,300 / 31,300) mm. L'inviluppo del rame è x16,050–16,735 e
y30,000–31,550 mm. Nella prova rettilinea a 0,75 mm il DRC ha misurato
0,125 mm di distanza da U17.9 (SYS_SS) a fronte di 0,200 mm richiesti.

Sul PCB ricaricato dopo refill coincidono le 121 firme DRC per tipo,
severità, UUID e posizione, i 574 gruppi elettrici preesistenti e le
289 coppie di isole aperte su 189 reti. Entrambi i nuovi segmenti sono
continui verso U15.5 e U17.10–12. Passano 917 verifiche di continuità del
layout e quattro del selettore USB. Il confronto integrale del PCB
conferma che le sole differenze sono i tre segmenti del raccordo.
I piani GND In1/In4 sono identici e le tre vie GND vicine conservano
le rispettive isole. Chiusure nette del candidato e del PCB adottato: 0.

Con rame esterno rettangolare da 35 µm a 20 °C, la resistenza geometrica
stimata del raccordo passa da 1,0344 a 0,9355 mΩ (−9,6%). La stima
esclude affollamento di corrente agli angoli, riscaldamento e tolleranze
del rame. Restano da qualificare caduta sotto carico, temperatura e
impedenza dei ritorni.

## Riproduzione

Padre Git `8ef8d092477b9c1d2d41e17031c2fa554988548d`, checkpoint PCB
LCSC `8718a38e`. Il replay adatta il
[lotto FAR-SW](https://github.com/alpacx/phoenix/commit/d2af1d89be4c6c3925865cb4f20a5a2dd73d8f38)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix. Due replay indipendenti
hanno prodotto PCB ed evidenza identici byte per byte.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-west-upper-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
