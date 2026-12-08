# MAIN-5V-BCU-NE-OUTLET-MAC

Il segmento B.Cu di +5V_MAIN `c21ebee0-1325-43a8-b145-82e8c53d7d00`
passa da 0,30 a 0,50 mm per 0,80 mm fra (79,30; 7,70) e (78,50; 7,70) mm.
L’asse resta fisso. Il rame risultante occupa x78,25–79,55 e y7,45–7,95 mm.

Il confronto fra i due PCB ricaricati dopo refill verifica che la sola
differenza sul disco sia la larghezza del segmento. Restano 121 firme DRC
per tipo, severità, UUID e posizione, 289 aperture su 189 reti e 574 gruppi
elettrici. Passano le 917 verifiche del checkpoint e le quattro del
selettore USB. Il tratto appartiene allo stesso gruppo di TP3.1 e C1203.1.
Restano identiche le isole delle quattro vie GND più vicine e le zone
riempite. Il saldo è di zero chiusure candidate e zero adottate.

Per il solo tratto, il modello rettangolare a 20 °C con rame da 35 µm
stima 1,314 → 0,788 mΩ (−40%). Restano da qualificare la caduta sotto
carico, la temperatura e l’impedenza dei ritorni.

## Riproduzione

Padre Git `fbc1102aa17ed382a1bd6259790b7b6e9e066454`, checkpoint LCSC
identificato dallo SHA-256 in `evidence.json`. Il replay adatta il
[replay TP3](https://github.com/alpacx/phoenix/commit/a427cfdc7c54241033ca5efab0c316da382708df)
e riusa KiCad 10.0.7 ARM64 e l’audit USB del progetto. Anche le proprietà
del segmento in KiCad consentono la modifica manuale della larghezza.
Il replay vincola la modifica all’UUID e verifica geometria e continuità
sul risultato salvato. [Manuale KiCad](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.pdf#page=75)

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-ne-outlet-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
