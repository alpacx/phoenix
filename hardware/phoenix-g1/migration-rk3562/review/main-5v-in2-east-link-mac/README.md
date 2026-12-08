# +5V_MAIN su In2.Cu — raccordo est

Sul checkpoint LCSC 8718a38e, allargamento da 0,80 a 0,81 mm
per 1,131 mm tra (62,30; 22,70) e (63,10; 21,90). Il tratto
6d269492-05a0-4edc-8edf-f6e842c3aa90 mantiene asse, estremi e spalle
a 0,80 mm. Il confronto dei PCB ricaricati dopo refill isola il delta
alle tre sezioni della stessa pista.

| Larghezza provata | Distanza da RESET_N | DRC aggiuntivi |
|---|---:|---:|
| 1,00 mm | 0,1071 mm (DRC) | 1 |
| 0,90 mm | 0,1571 mm (DRC) | 1 |
| 0,81 mm | 0,2021 mm (geometria nominale) | 0 |

Il minimo DRC è 0,20 mm. RESET_N è la pista In2.Cu
65c45d78-c9a2-40b7-b354-a678e9473556, larga 0,20 mm. La distanza
tra gli assi paralleli è 1/√2 mm. Il margine nominale di 2,1 µm
richiede valutazione con le tolleranze produttive. La stima resistiva
usa rame interno da 17,5 µm come ipotesi e non qualifica portata o
temperatura a pieno carico.

Sul PCB ricaricato, 121 firme DRC identiche per UUID e XY, 289 aperture
su 189 reti, 917 coppie del checkpoint e quattro del selettore USB.
Preservati i gruppi di rame e le quattro vie GND più vicine con i
rispettivi gruppi. Zero chiusure sul candidato e zero chiusure adottate.

## Riproduzione

Padre Git `93fef93b43d29d2b696461091b868a6d6b1c5d76`.
Il replay adatta quello di `0fbed47f` e riusa KiCad 10 e l'audit USB
del progetto. Per ripetere una prova respinta, sostituire
temporaneamente `WIDTH = 0.81` con 0.90 oppure 1.00 e leggere
`refill-candidate/drc.json` dopo l'assertion attesa.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in2-east-link-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
