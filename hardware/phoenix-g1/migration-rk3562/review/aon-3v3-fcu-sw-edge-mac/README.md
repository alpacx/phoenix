# Riposa del ramo +3V3_AON sul bordo sud-ovest

Sul checkpoint LCSC 8718a38e, il segmento F.Cu
`1ff52ba7-3d71-426a-a973-3762a6b12b77` va da (3,380; 28,800)
a (4,700; 28,950) mm. Il candidato conserva gli estremi e i raccordi da
0,25 mm, trasla la sezione centrale di 15,909 µm verso Y crescente e la
allarga a 0,30 mm per 0,755 mm. La lunghezza totale passa da 1,328 a
1,360 mm. Nel modello a 20 °C con rame uniforme da 35 µm la resistenza
del segmento passa da 2,618 a 2,432 mΩ (−7,1%). Resistenza fisica e
risposta transitoria restano da misurare.

Dopo refill e ricarica KiCad conserva le 121 firme DRC per tipo, gravità,
UUID e posizione e le 289 aperture fra le stesse isole su 189 reti.
Il confronto del rame conserva i 574 gruppi elettrici e i 21 pad del
ramo. Il PCB combinato verifica 917 coppie del checkpoint e quattro
del selettore USB. I piani riempiti e le isole delle quattro vie GND
più vicine coincidono. In1 e In4 coprono ciascuno tutti i 2.121 campioni
della sezione allargata. Chiusure sul candidato 0, chiusure adottate 0.

## Riproduzione

Dal feature con KiCad 10.0.7 su macOS. Il replay riusa pcbnew, il DRC
nativo, il controllo USB di Phoenix e il replay del gomito sud
`4897ab87`.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-sw-edge-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno restituito PCB ed evidenza identici byte per byte.
Il PCB è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli hash e
i conteggi sono in [evidence.json](evidence.json).
