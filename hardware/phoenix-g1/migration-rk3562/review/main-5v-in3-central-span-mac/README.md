# MAIN-5V-IN3-CENTRAL-SPAN-MAC

Su In3.Cu il tratto +5V_MAIN `c45d639f-5928-4459-9f52-d6908f6c5f8f`
passa da 1,00 a 1,40 mm per 1,00 mm fra (55,75; 18,20) e
(56,75; 18,20) mm. Il confronto integrale fra i PCB ricaricati
limita il delta al tratto e ai suoi due raccordi collineari.
Vie, fori, componenti, regole e geometria dei piani In1/In4 sono conservati.

La prima prova di allargamento fino a (59,75; 18,20) è stata respinta
con due corti DRC verso le vie GND da 0,60 mm alle coordinate
(58,00; 17,20) e (59,40; 17,20), UUID
`d37efb60-f11b-4750-bb51-9a7af90a1f25` e
`72eba6e0-487a-4876-a998-3bc0edbe0318`. Per ripeterla, impostare
`FIRST = (59.75, 18.20)` in una copia del replay nella stessa directory.

Dopo refill e reload, il candidato conserva 121 firme DRC per tipo,
severità, UUID e XY, e 289 aperture su 189 reti. Il confronto conserva
i 574 gruppi elettrici, i 289 abbinamenti fra isole aperte e i gruppi di
quattro vie di ritorno GND locali. I due raccordi risultano continui.
Passano 917 controlli di layout e quattro del selettore USB.

La resistenza stimata del tratto da 6,75 mm passa da 7,656 a 7,332 mΩ
(−4,23%) con un modello rettangolare di rame interno da 15,2 µm a 20 °C.
Portata, caduta sotto carico e temperatura restano da qualificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Padre Git `7f35c28b`, checkpoint LCSC `8718a38e`. Il replay adatta
quello di EAST-DIAGONAL (`5de68b87`) e usa i controlli Phoenix del
selettore USB e DRC, refill e reload nativi KiCad 10.0.7.
Il PCB candidato è generato dal replay. Il suo SHA-256 è in
`evidence.json`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-central-span-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
