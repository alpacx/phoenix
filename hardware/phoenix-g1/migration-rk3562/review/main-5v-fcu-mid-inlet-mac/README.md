# MAIN-5V-FCU-MID-INLET-MAC

Su copia del checkpoint LCSC, il tratto orizzontale +5V_MAIN su F.Cu da
(60,60; 21,20) a (61,75; 21,20) conserva gli estremi e l’asse. La sezione
centrale x60,93–61,42 mm passa da 0,50 a 0,65 mm, con spalle da 0,50 mm.
Il rame rientra nella finestra x60,20–62,15 y20,80–21,60 mm. Il confronto
del PCB dopo refill e ricarica isola il delta ai tre segmenti del replay,
compreso il segmento originale 68eca4db-96d7-4ec8-aad3-07c9e11f5f50.

Il DRC conserva le 121 firme per tipo, severità, UUID e coordinate.
Restano 289 aperture su 189 reti, con le stesse coppie di isole. Sono
verificate 917 coppie del layout e quattro del selettore USB. Il ramo
mantiene la continuità fra TP3.1 e U10.D1/D2/E1/E2. Le quattro vie GND
più vicine conservano i rispettivi gruppi di continuità e il rame dei
piani dopo refill coincide con quello del padre.

Il modello di striscia a 20 °C con rame esterno da 35 µm stima
1,133 → 1,022 mΩ per il tratto (−9,8%). La stima riguarda la sola
pista. Portata, temperatura e caduta sotto carico restano da qualificare.
Zero collegamenti chiusi sul candidato e zero chiusure adottate.

## Riproduzione

Padre Git `6921d06123e4d1b882d292a979f9ab5a1702f972`. Il replay adatta
[la prova del collo sud](https://github.com/alpacx/phoenix/commit/4429ca3e3ad4b5bfb128b954e2ce8fc8b29ef2fc)
e riusa le verifiche di continuità e del selettore USB del progetto.
KiCad 10.0.7 ARM64 esegue il refill e il DRC. Il replay fissa i nuovi UUID
e verifica il PCB ricaricato. Due esecuzioni hanno prodotto PCB ed
evidenza identici.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-mid-inlet-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
