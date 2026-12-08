# MAIN-5V-IN3-NE-LINK-MAC

Il segmento In3.Cu di +5V_MAIN `27167b37-1d81-4437-a2eb-43af4b7abd6f`
passa da 1,00 a 1,08 mm su 1,30 mm di asse. Gli estremi restano
(75,15; 10,45) e (73,85; 10,45) mm. Il rame candidato occupa
x73,31–75,69 e y9,91–10,99 mm entro la finestra prenotata.
Il confronto dei PCB serializzati dopo refill conferma che il delta è
limitato alla larghezza di quel segmento, con piani In1/In4 identici.

Il candidato ricaricato conserva 121 firme DRC per tipo, severità,
UUID e XY, 289 aperture su 189 reti e la partizione di 574 isole dei pad.
Le verifiche Phoenix ritrovano 917 coppie del layout e quattro del selettore
USB. Il ramo conserva i suoi 26 pad e la via GND della finestra di
controllo conserva la propria isola. Il modello a sezione rettangolare
con rame nominale da 15,2 µm a 20 °C stima 1,474 → 1,365 mΩ per il
tratto (−7,4%). Caduta e temperatura sotto carico restano da misurare.
Zero chiusure candidate e zero adottate. Hash e conteggi in
[evidence.json](evidence.json).

Le prove CAD a larghezza maggiore sono state fermate dal DRC sulla
copia salvata con minimo richiesto 0,2000 mm.

| Larghezza (mm) | Oggetto indicato dal DRC | Clearance (mm) |
|---|---|---:|
| 1,15 | +1V1_LPDDR4 `9ab0357f-027d-4759-90bd-8fcd5c83207b`, (74,25; 9,60) | 0,1750 |
| 1,25 | J2.SHIELD0 `4ca2842a-500c-40c7-bda0-e18920f251ae`, (75,64; 12,26) | 0,1707 |
| 1,40 | +1V1_LPDDR4 `64a5ce19-1e47-41b9-ae10-2197f6b60e35`, (74,95; 9,45) | 0,1500 |

## Riproduzione

Padre Git `32bc4547`, PCB LCSC `8718a38e`. Il replay adatta il
[verificatore del tratto verticale ovest](https://github.com/alpacx/phoenix/commit/1e86de3733e4f37ce67ced7fbeeb1a25b677568d)
e riusa le verifiche di connettività del selettore USB. KiCad 10.0.7
fornisce l'edit per UUID con pcbnew e il DRC con refill tramite CLI.
Le librerie e i binari KiCad sono dipendenze locali.
[Manuale CLI](https://docs.kicad.org/10.0/en/cli/cli.html) · [Licenze KiCad](https://www.kicad.org/about/licenses/)

Dalla radice del feature su macOS

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-ne-link-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
