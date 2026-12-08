# MAIN-5V-IN3-SOUTH-NECK-MAC

Il collo +5V_MAIN su In3.Cu `aac87709-c37c-458b-9dc3-72120ed66c0f`
passa da 0,30 a 0,60 mm per 2,80 mm. Gli estremi restano
(45,60; 32,50) e (45,60; 35,30) mm. Il rame candidato occupa
x45,30–45,90 e y32,20–35,60 mm. Il confronto dei file dopo refill
isola la sola modifica di larghezza e conferma geometria identica per
piani In1/In4, vie, pad e piste circostanti.

Dopo il reload il candidato conserva 121 firme DRC per tipo, severità,
UUID e XY, 289 aperture su 189 reti e la partizione delle 574 isole dei
pad. KiCad può scegliere altri oggetti come estremi grafici delle ratline: il confronto per isole di rame conferma le stesse 289 coppie aperte. Restano valide 917 coppie del layout e 4 del selettore USB. Il
ramo conserva i suoi 26 pad e la via di massa locale conserva la
propria isola. Il modello a sezione rettangolare con rame nominale da
15,2 µm a 20 °C stima 10,586 → 5,293 mΩ (−50%) per il solo tratto.
Caduta sotto carico, temperatura e qualifica fisica restano da misurare.
Chiusure candidate e adottate entrambe a zero.

## Riproduzione

Padre Git `2a06b0c0`, PCB LCSC `8718a38e`. Si riusano il
[replay del lotto nord-est](https://github.com/alpacx/phoenix/commit/a4630a8f0a834c5b4f810192333c2c04bda4c4e8),
le verifiche Phoenix del selettore USB e KiCad 10.0.7 per l'edit
puntuale e il refill. Due esecuzioni producono lo stesso PCB
ricaricabile e lo stesso rapporto [evidence.json](evidence.json).

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-south-neck-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
