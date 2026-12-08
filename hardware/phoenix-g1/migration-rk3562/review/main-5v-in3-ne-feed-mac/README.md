# MAIN-5V-IN3-NE-FEED-MAC

Candidato sul checkpoint LCSC `8718a38e`. La sezione centrale della pista
+5V_MAIN `5fbf4cea-c874-4ff6-89cb-baf118c6a5d1` su In3.Cu passa da 1,00 a
1,05 mm per 0,778 mm tra (73,00; 11,30) e (72,45; 11,85).
Asse, estremità e spalle da 1,00 mm conservano la geometria di partenza.
Il rame allargato rientra nella finestra x71,85–73,60 y10,70–12,45 mm.

A 1,15 mm KiCad rileva una clearance di 0,1899 mm verso la via
EXP_I2C_SDA a (73,30; 12,40), inferiore al requisito di 0,2000 mm.
Il tratto da 1,05 mm recupera 0,0500 mm rispetto alla prova respinta.
Il modello del solo segmento a 20 °C con rame interno da 18 µm stima
3,318531 → 3,283056 mΩ. Restano da qualificare corrente e temperatura
sulla scheda fisica.

Dopo refill e ricarica KiCad 10.0.7 conserva 121 firme DRC per UUID e XY,
289 aperture sulle stesse 189 reti e gli stessi 574 gruppi elettrici.
Passano 917 verifiche del checkpoint e quattro del selettore USB.
Il confronto dei PCB ricaricati, esclusa la sola pista ripartita, conserva
tutta la geometria dei piani e degli altri oggetti. Le quattro vie GND
più vicine conservano i rispettivi gruppi. Chiusure candidate e adottate 0.

## Riproduzione

Dalla radice del feature eseguire con il Python di KiCad 10.0.7 e una
directory di destinazione ancora inesistente.

```sh
kicad_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-ne-feed-mac
"$kicad_python" "$lot/replay.py" /tmp/phoenix-ne-feed-105
cmp "$lot/evidence.json" /tmp/phoenix-ne-feed-105/evidence.json
```

Il candidato è in `refill-candidate/phy-joint.kicad_pcb` nel percorso
di destinazione. Per riprodurre la clearance respinta usare una nuova
destinazione e passare `1.15` come secondo argomento. KiCad salva
`refill-candidate/drc.json` prima che lo script segnali la regressione.
