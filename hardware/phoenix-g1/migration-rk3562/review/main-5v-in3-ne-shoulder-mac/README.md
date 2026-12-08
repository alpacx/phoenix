# MAIN-5V-IN3-NE-SHOULDER-MAC

Sul checkpoint LCSC `8718a38e`, allargamento da 1,00 a 1,10 mm
per 0,156 mm della pista +5V_MAIN In3.Cu
`83fba8e7-7ff7-4296-be2d-9fbfc415be4e`, fra (76,53; 9,17) e
(76,42; 9,28). Il rame aggiunto rientra in x75,86–77,09 e y8,60–9,86 mm.
Le spalle da 1,00 mm conservano asse ed estremi. Il modello a 20 °C
con rame interno da 18 µm stima 1,489953 → 1,476408 mΩ per la pista
intera. Restano da qualificare corrente e temperatura sul prototipo.

KiCad 10.0.7, dopo refill e ricarica, conserva le 121 firme DRC per
tipo, gravità, UUID e XY, le 289 aperture fra gli stessi gruppi su 189
reti e i 574 gruppi elettrici. Passano 917 verifiche del checkpoint e
quattro del selettore USB. Il confronto integrale, esclusa la pista
ripartita, conserva i piani e tutti gli altri oggetti. Le quattro vie
GND più vicine conservano i loro gruppi. Zero chiusure candidate e adottate.

## Riproduzione

Il replay riusa il controllo nativo di KiCad e le verifiche di
MAIN-5V-IN3-NE-FEED-MAC. Eseguire dalla radice del feature con una
directory di destinazione inesistente.

```sh
kicad_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-ne-shoulder-mac
"$kicad_python" "$lot/replay.py" /tmp/phoenix-ne-shoulder-110
cmp "$lot/evidence.json" /tmp/phoenix-ne-shoulder-110/evidence.json
```

Il candidato ricaricabile è in `refill-candidate/phy-joint.kicad_pcb`
nella directory di destinazione.
