# MAIN-5V-IN2-SOUTH-DIAGONAL-MAC

Sul checkpoint LCSC `8718a38e`, la sezione di +5V_MAIN su In2.Cu
fra (58,00; 30,12) e (57,40; 31,20) mm passa da 0,80 a 1,10 mm.
Il tratto originale `661062cc-5842-4edc-9a8b-d56e5622ed5e` conserva asse ed
estremi. Le spalle conservano 0,80 mm. Il rame aggiunto rientra in
x56,85–58,75 e y29,21–31,75 mm. La stima resistiva dell'intero tratto di
8,237 mm, con rame interno da 18 µm a 20 °C, scende da 9,860926 a
9,457524 mΩ (−4,09%). Corrente e temperatura restano da qualificare.

La prima prova portava l'inizio dell'allargamento a (58,20; 29,76) mm.
Il DRC rilevava 0,1081 mm contro i 0,2000 mm richiesti dalla via
PHY_CFG_EXT `6098df7b-f6cc-490c-9189-4163058285c6` a (59,025; 30,075).
Arretrare l'inizio di 0,412 mm lungo l'asse ha eliminato la violazione.

KiCad 10.0.7 conserva dopo refill e reload le 121 firme DRC per tipo,
gravità, UUID e XY, le 289 aperture fra gli stessi gruppi su 189 reti
e i 574 gruppi elettrici. Passano 917 verifiche del checkpoint e quattro
del selettore USB. Il confronto integrale, esclusa la pista ripartita,
conserva gli altri oggetti e i riempimenti. Le quattro vie GND più
vicine conservano i loro gruppi e ciascuno dei due piani In1 e In4
copre tutti i 2.121 campioni della fascia rettangolare allargata.
Zero chiusure candidate e adottate.

## Riproduzione

Il replay adatta il controllo nativo KiCad e le verifiche di
MAIN-5V-IN3-SE-ELBOW-MAC (`e134703a`). Eseguire dalla radice del
feature con una directory di destinazione inesistente.

```sh
kicad_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in2-south-diagonal-mac
"$kicad_python" "$lot/replay.py" /tmp/phoenix-in2-south-110
cmp "$lot/evidence.json" /tmp/phoenix-in2-south-110/evidence.json
```

Il candidato ricaricabile è in `refill-candidate/phy-joint.kicad_pcb`
nella directory di destinazione. Gli hash completi sono in
[`evidence.json`](evidence.json).
