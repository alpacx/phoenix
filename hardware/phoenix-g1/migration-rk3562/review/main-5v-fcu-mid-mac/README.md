# MAIN-5V-FCU-MID-MAC

Il candidato allarga da **0,40 a 0,43 mm** il segmento +5V_MAIN F.Cu
`c2a77ab6-dddc-43ec-93a1-5bc992a6d1c0` del checkpoint LCSC, fra
(63,40; 20,80) e (66,75; 20,80) mm. Il padre Git è
`a7b694f6aebdc035ac2895a5a3336743bf06d57b`. Il replay riprende la
procedura KiCad 10.0.7 di MAIN-5V-IN3-NE-MAC e il verificatore Phoenix.

A 0,65 mm il primo reload ha rilevato due violazioni di clearance a
fronte di 0,20 mm richiesti. Le distanze erano 0,098 mm verso
L1001.1 CPU_SW (`f86a2e02-6a3f-4857-85ec-9b09da9a9256`) e
0,175 mm verso la via GND `6bee9121-042d-4280-b59f-13d9f77c4063`.
La variante da 0,43 mm ritrae ciascun bordo di 0,11 mm rispetto alla
prova da 0,65 mm.

Dopo refill e reload, tutte le 121 firme DRC coincidono per tipo,
severità, UUID e XY. Restano 289 aperture su 189 reti. Il verificatore
conserva 917 coppie e quattro collegamenti del selettore USB. Il
replay confronta anche le isole del ramo modificato, dell'alimentazione
principale, della via GND adiacente e di tre pad GND. Ripristinando
la larghezza originale si riottiene byte per byte il padre preparato
allo stesso modo, inclusi il rame dei piani In1 e In4, land e fori.

Per i 3,35 mm del segmento, il modello a sezione rettangolare con rame
da 35 µm a 20 °C stima **4,125 → 3,837 mΩ** (−7,0%). Caduta, temperatura,
tolleranze CAM e impedenza del ritorno sull'assieme restano da qualificare.
Zero chiusure candidate e zero adottate.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-mid-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```

Due replay hanno prodotto PCB ed evidenza byte-identici. L'evidenza
riporta gli hash SHA-256 del padre e del candidato.
