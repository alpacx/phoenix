# MAIN-5V-IN3-EAST-DIAGONAL-MAC

Su In3.Cu la sezione centrale del tratto +5V_MAIN
`0fc2156a-ef3b-42fd-9996-d10a9ee66715` passa da 1,00 a 1,40 mm per
3,111 mm. I punti di raccordo sono (64,75; 14,55) e (62,55; 16,75) mm.
L'asse, gli estremi e la larghezza delle due code restano invariati.
Il confronto integrale dopo refill e reload limita il delta ai tre
segmenti e conferma geometria identica dei piani di massa In1/In4,
delle vie, dei componenti e del resto del rame.

Il DRC conserva 121 firme per tipo, severità, UUID e XY, e 289 aperture
su 189 reti. Il confronto delle isole conserva i 289 abbinamenti fra
isole aperte, i 574 gruppi elettrici e i gruppi di quattro via GND
circostanti. Entrambi i raccordi nuovi risultano continui dopo reload.
La copia con il selettore supera 917 controlli di layout e quattro USB.

La stima per il solo tratto passa da 8,020 a 7,012 mΩ (−12,57%),
assumendo rame interno da 15,2 µm a 20 °C. Restano da qualificare
portata, caduta sotto carico e temperatura. Zero chiusure candidate
e zero adottate.

## Riproduzione

Padre Git `27fecb7a`, checkpoint LCSC `8718a38e`. Il replay adatta
quello di WEST-SPAN (`0a002e20`) e riusa i controlli Phoenix del
selettore USB e DRC, refill e reload nativi KiCad 10.0.7. Il candidato
è il PCB generato dal replay, con SHA-256 registrato in `evidence.json`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-east-diagonal-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
