# MAIN-5V-IN3-MID-VERTICAL-MAC

Su In3.Cu il tratto +5V_MAIN e345e751-ddca-4107-a8c6-3a7eee99a52d
conserva gli estremi (52,80 / 19,75) e (52,80 / 23,55) mm. La sezione
fra y22,15 e y23,13 mm si sposta di 0,12 mm a est e passa da 1,00 a
1,20 mm di larghezza. Due diagonali a 45° e due code da 1,00 mm
raccordano il nuovo asse al rame precedente.

L’allargamento in asse a 1,25 mm fra y20,30 e y23,00 ha prodotto
quattro violazioni di clearance, due verso WIFI_VBAT e due verso
EXP_SPI_MOSI. Le prove più corte in asse, da y21,45 a y22,45 e da
y21,45 a y22,10, hanno lasciato una violazione verso EXP_SPI_MOSI
17cc1e12-8a7d-491a-b892-972fcba12ce6. La prima posa spostata
(x52,92, y22,37–22,95, larghezza 1,20 mm) ha superato il DRC ma
ha portato la resistenza stimata da 4,310 a 4,313 mΩ. La sezione
più lunga consegnata porta la stima a 4,237 mΩ (−1,68%), inclusa
la lunghezza dei raccordi. Il modello usa rame interno da 15,2 µm
a 20 °C e sezioni rettangolari. Caduta sotto carico e temperatura
restano da misurare sul prototipo.

Il confronto integrale delle copie dopo refill e ricarica circoscrive
il delta ai cinque segmenti del tratto. I piani di ritorno e i gruppi
delle tre vie GND vicine sono conservati. Il candidato mantiene 121
firme DRC per tipo, severità, UUID e XY, 917 coppie di layout, quattro
coppie USB, 574 gruppi elettrici e 289 aperture su 189 reti. I quattro
raccordi aggiunti sono continui con la sezione allargata. Chiusure
candidate e adottate pari a zero.

## Riproduzione

Padre Git 259fb589, checkpoint LCSC identificato dallo SHA-256 in
evidence.json. Il replay riusa KiCad 10.0.7 per refill, DRC e
connettività, il controllo Phoenix del selettore USB e il replay
LOWER-LINK (89ae776e) adattato ai raccordi diagonali.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-mid-vertical-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
