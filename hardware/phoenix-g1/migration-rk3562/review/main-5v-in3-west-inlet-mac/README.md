# MAIN-5V-IN3-WEST-INLET-MAC

Sul checkpoint LCSC `8718a38e`, la sezione di +5V_MAIN su In3.Cu fra
(18,54; 31,54) e (18,74; 31,74) mm passa da 1,00 a 1,12 mm per 0,283 mm.
Il tratto originale `da44ff44-a401-4e45-bc26-91d820407edf` conserva asse ed
estremi. I raccordi restano larghi 1,00 mm. Il modello a sezione rettangolare
con rame interno da 18 µm a 20 °C stima 2,438→2,409 mΩ sull'intero tratto
di 2,546 mm. Corrente e temperatura restano da qualificare a banco.

Dopo refill e ricarica KiCad 10.0.7 conserva 121 firme DRC per tipo, gravità,
UUID e XY, 289 aperture fra gli stessi gruppi su 189 reti e 574 gruppi
elettrici. Passano 917 verifiche di continuità e quattro del selettore USB.
I due nuovi raccordi appartengono al gruppo originale +5V_MAIN e le quattro
vie GND più vicine conservano la connettività. Il confronto integrale
conferma il delta limitato alla pista suddivisa e geometria dei piani
identica. Sulla fascia allargata In4 copre 2.121/2.121 punti, In1
1.288/2.121. Zero chiusure candidate e adottate.

## Riproduzione

Il replay riusa KiCad e le verifiche di MAIN-5V-IN2-SOUTH-BEND-MAC
(`d9de1c05`). Dalla radice del feature, con una destinazione inesistente:

```sh
kp=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-west-inlet-mac
"$kp" "$lot/replay.py" /tmp/phoenix-in3-west-inlet-replay
cmp "$lot/evidence.json" /tmp/phoenix-in3-west-inlet-replay/evidence.json
```

Due replay hanno prodotto lo stesso PCB byte per byte. Il candidato è
`refill-candidate/phy-joint.kicad_pcb` nella destinazione. Gli hash completi
sono in [evidence.json](evidence.json).
