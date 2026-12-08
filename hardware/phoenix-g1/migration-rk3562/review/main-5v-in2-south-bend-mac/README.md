# MAIN-5V-IN2-SOUTH-BEND-MAC

Sul checkpoint LCSC `8718a38e`, il tratto centrale di +5V_MAIN su In2.Cu
fra (53,00; 31,95) e (53,60; 32,55) mm passa da 0,80 a 1,15 mm.
La pista originale `65112a07-7074-4340-b35a-b2b19f3a24ac` conserva asse ed
estremi. Le spalle restano larghe 0,80 mm. La stima resistiva dell'intero
tratto di 1,980 mm, con rame interno da 18 µm a 20 °C, scende da 2,370 a
2,061 mΩ (−13,0%). Corrente e temperatura restano da qualificare a banco.

Dopo refill e ricarica KiCad 10.0.7 conserva 121 firme DRC per tipo,
gravità, UUID e posizione, 289 aperture fra gli stessi gruppi su 189 reti
e 574 gruppi elettrici. Passano 917 verifiche di continuità più quattro
del selettore USB. Il confronto integrale conferma che il delta è
limitato al segmento suddiviso. I piani GND e i gruppi delle quattro vie
GND più vicine sono invariati. In1 copre tutti i 2.121 punti campionati
nella fascia allargata e In4 ne copre 538. Zero chiusure candidate e adottate.

## Riproduzione

Il replay riusa KiCad e adatta le verifiche di
MAIN-5V-IN2-SOUTH-DIAGONAL-MAC (`348a27c5`). Due esecuzioni hanno prodotto
lo stesso PCB ricaricabile byte per byte. Dalla radice del feature usare
una directory di destinazione inesistente.

```sh
kp=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in2-south-bend-mac
"$kp" "$lot/replay.py" /tmp/phoenix-in2-south-bend
cmp "$lot/evidence.json" /tmp/phoenix-in2-south-bend/evidence.json
```

Il candidato è in `refill-candidate/phy-joint.kicad_pcb` sotto la directory
di destinazione. Gli hash completi sono in [evidence.json](evidence.json).
