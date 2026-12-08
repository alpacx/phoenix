# MAIN-5V-FCU-FAR-SW-MAC

Su F.Cu il tratto +5V_MAIN `135d7803-0954-49c4-a516-8db3f4ea8236`
passa da 0,50 a 0,70 mm fra (7,912 / 33,695) e (7,900 / 33,800) mm.
L'inviluppo del nuovo rame è x7,550–8,262 e y33,345–34,150 mm.
Il confronto dei PCB ricaricati dopo refill conferma la sola variazione
di larghezza. I piani GND In1/In4 sono identici e la via di massa
locale conserva la stessa isola.

Il DRC conserva le 121 firme per tipo, severità, UUID e posizione,
senza regressioni. Coincidono i 574 gruppi elettrici e le coppie
di isole delle 289 aperture su 189 reti. Passano le 917 verifiche
di connettività del layout e le quattro del selettore USB. Il candidato
ha zero chiusure nette. Il saldo adottato è zero.

Per il solo tratto di 0,1057 mm, con rame rettangolare da 35 µm
a 20 °C, la resistenza stimata scende da 0,1041 a 0,0744 mΩ
(−28,6%). Portata, temperatura, caduta sotto carico e impedenza
dei ritorni richiedono qualifica fisica.

## Riproduzione

Padre Git `2c6da61b0cb2dd36b8a84e11abbbc62cd6057838`,
checkpoint PCB LCSC `8718a38e`. Il replay adatta il
[lotto SW-TAIL](https://github.com/alpacx/phoenix/commit/f7b659ef714)
e riusa KiCad 10.0.7 ARM64 e l'audit USB Phoenix. I due replay
producono PCB ricaricati ed evidenza identici byte per byte.
Gli hash completi sono in [evidence.json](evidence.json).

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-far-sw-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
