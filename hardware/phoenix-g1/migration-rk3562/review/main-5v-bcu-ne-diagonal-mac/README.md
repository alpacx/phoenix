# MAIN-5V-BCU-NE-DIAGONAL-MAC

Su B.Cu, la sezione centrale della diagonale +5V_MAIN
`56197a7d-609c-41e7-9810-073415cfaffb` passa da 0,30 a 0,44 mm
per 0,283 mm, fra (78,91; 6,96) e (79,11; 7,16) mm. I raccordi
da 0,30 mm conservano asse ed estremi della diagonale originale.
La sezione allargata occupa x78,69–79,33 e y6,74–7,38 mm.

Dopo refill, salvataggio e reload, il confronto isola il delta ai
tre segmenti della diagonale. Le 121 firme DRC per tipo, severità,
UUID e XY coincidono. Le 289 aperture su 189 reti conservano le
stesse coppie di isole. Passano 917 verifiche di continuità del
checkpoint e quattro del selettore USB. I tre segmenti appartengono
al gruppo che include TP3.1 e C1203.1. Si conservano i 574 gruppi,
le isole delle quattro vie GND più vicine e il rame delle zone
riempite, inclusi i piani In1 e In4. Zero chiusure candidate e zero
adottate.

Per l'intera diagonale da 0,877 mm, il modello a sezione rettangolare
con rame esterno da 35 µm e resistività a 20 °C stima 1,440 → 1,292 mΩ
(−10,3%). Restano da qualificare corrente, caduta reale e temperatura
sulla scheda.

## Riproduzione

Padre Git `3104cd3684069de9e789944e317c0ee503997fc4`. Il replay adatta
quello dell'uscita nord-est e usa l'audit USB esistente e KiCad 10.0.7
ARM64 per refill, DRC e connettività. L'editor KiCad permette di
replicare la stessa segmentazione e larghezza. Lo script fissa gli
UUID dei nuovi segmenti e verifica il risultato dopo reload. Due
esecuzioni producono PCB ed evidenza identici. [Replay dell'uscita nord-est](https://github.com/alpacx/phoenix/commit/8ece7cdd4048541032ac93fbd5e11e8fa2a48b56) · [Manuale KiCad](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-bcu-ne-diagonal-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
