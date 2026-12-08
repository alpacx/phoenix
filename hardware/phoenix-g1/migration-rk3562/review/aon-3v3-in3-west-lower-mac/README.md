# AON-3V3-IN3-WEST-LOWER-MAC

Sul checkpoint LCSC, la spalla sud del tratto In3.Cu 4751da88 di
+3V3_AON si sposta da x9,85 a x9,88 mm tra y21,55 e y22,02 mm.
La sezione riposata è larga 0,30 mm per 0,47 mm. I raccordi a 45°
restano larghi 0,20 mm. La modifica del contorno del rame è contenuta
nella finestra prenotata x9,55–10,15 y21,35–22,25 mm. Il replay parte dal
checkpoint LCSC e condivide il tratto sorgente con AON-3V3-IN3-WEST-MAC.
Per applicare entrambi i delta occorre ricomporre il tratto e ripetere
le verifiche sul risultato combinato.

Dopo refill e ricarica, KiCad conserva 121 firme DRC per tipo, severità,
UUID e XY, con zero regressioni. Coincidono i 574 gruppi elettrici e le
289 coppie di isole aperte su 189 reti. Il controllo combinato verifica
917 coppie del layout e quattro del selettore USB. I quattro raccordi
interni della nuova posa sono continui con i 21 pad preesistenti del ramo.
Le quattro vie GND più vicine conservano i rispettivi gruppi. Sottraendo
i segmenti interessati, i due PCB normalizzati coincidono byte per byte,
inclusi i riempimenti In1 e In4. Zero chiusure candidate e adottate.

Il modello a sezione rettangolare con rame interno da 18 µm a 20 °C stima
per il tratto intero 34,480 → 33,849 mΩ (−1,83%). Restano da qualificare
corrente ammissibile, caduta sotto carico e risposta transitoria.

## Riproduzione

Il replay adatta il coupon AON-3V3-IN3-EAST-SHELF-MAC e riusa KiCad nativo
e la verifica Phoenix del selettore USB. Eseguire dal checkout completo
del feature. Per un checkout sparso, impostare PHOENIX_MIGRATION_ROOT
alla directory della migrazione in un checkout con lo stesso checkpoint.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-west-lower-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay con KiCad 10.0.7 hanno prodotto lo stesso PCB byte per byte.
Il PCB è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli hash SHA-256
del padre e del candidato sono in [evidence.json](evidence.json).
