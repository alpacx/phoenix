# MAIN-5V-IN3-SE-ELBOW-MAC

Sul checkpoint LCSC `8718a38e`, allargata da 1,50 a 1,65 mm la sezione
In3.Cu di +5V_MAIN da (50,10; 35,10) a (50,70; 34,50) mm, lunga
0,849 mm. Il tratto originale `d4570af6-df8c-49e7-8838-4c8c9674da0b`
conserva asse ed estremi. Il rame aggiunto rientra in x49,23–51,57 e
y33,63–35,97 mm. La stima resistiva dell'intero tratto, con rame interno
da 18 µm a 20 °C, scende da 0,903002 a 0,853747 mΩ (−5,45%).
Corrente e temperatura restano da qualificare sul prototipo.

KiCad 10.0.7 conserva dopo refill e reload le 121 firme DRC per tipo,
gravità, UUID e XY, le 289 aperture fra gli stessi gruppi su 189 reti
e i 574 gruppi elettrici. Passano 917 verifiche del checkpoint e quattro
del selettore USB. Il confronto integrale, esclusa la pista ripartita,
conserva piani e oggetti. Le quattro vie GND più vicine conservano i loro
gruppi. Zero chiusure candidate e adottate.

## Riproduzione

Il replay adatta il controllo nativo KiCad e le verifiche di
MAIN-5V-IN3-NE-SHOULDER-MAC (`4e5fc188`). Eseguire dalla radice del
feature con una directory di destinazione inesistente.

```sh
kicad_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-se-elbow-mac
"$kicad_python" "$lot/replay.py" /tmp/phoenix-se-elbow-165
cmp "$lot/evidence.json" /tmp/phoenix-se-elbow-165/evidence.json
```

Il candidato ricaricabile è in `refill-candidate/phy-joint.kicad_pcb`
nella directory di destinazione.
