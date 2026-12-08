# AON-3V3-FCU-NW-ESCAPE-MAC

Sul checkpoint LCSC 8718a38e, il segmento F.Cu +3V3_AON
`70823891-645e-4c6a-bb17-8cb5de9c6e4a` conserva gli estremi
(4,90; 11,20) e (4,35; 10,65) mm. Il nuovo tratto centrale da 0,24 mm
corre da (4,76; 11,08) a (4,50; 10,82) mm, con quattro raccordi da
0,20 mm. La lunghezza totale passa da 0,778 a 0,781 mm.

Sul candidato ricaricato dopo il riempimento, il DRC conserva 121 firme
per tipo, severità, UUID e coordinate. Restano 289 aperture su 189 reti
e coincidono le relative coppie di isole elettriche. KiCad può spostare
i marker scegliendo un altro oggetto della stessa isola. Il replay
verifica 574 gruppi elettrici, 917 coppie del checkpoint e quattro
continuità USB. I quattro ritorni GND più vicini conservano la loro
continuità. I piani coincidono byte per byte e tutti i 2.121 punti
campionati sulla sezione centrale ricadono su GND in In1 e in In4.

Il modello di pista a 20 °C con rame da 35 µm stima 1,916 → 1,773 mΩ
sul tratto locale (−7,5%). La stima esclude rame adiacente, vie e
variazioni termiche. Nessuna misurazione su scheda fisica. Chiusure
sul candidato e adottate pari a zero.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-nw-escape-mac
scratch=$(mktemp -d)
PATH="$k/MacOS:$PATH" "$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il replay adatta il precedente northwest bridge (`986269c8`) e usa
le API native KiCad e le verifiche di continuità Phoenix, incluso il
selettore USB. Le coordinate e gli UUID dei cinque segmenti sono
nel replay. Il PCB riproducibile è in
`$scratch/run/refill-candidate/phy-joint.kicad_pcb`.
