# AON-3V3-FCU-WEST-CROSSBAR-MAC

Su copia del checkpoint LCSC, il tratto +3V3_AON F.Cu
`0cbdbfad-b8b4-437e-a84f-df4d30ea3e4f` conserva asse ed estremi.
Tra x16,11 e x16,49 mm a y17,75 mm, 0,38 mm di pista passano da
0,20 a 0,32 mm. Le due spalle restano larghe 0,20 mm. La lunghezza
totale è 0,90 mm. La prova riusa pcbnew, kicad-cli, la verifica USB
del progetto e il replay del lotto AON-3V3-FCU-WEST-DIAGONAL-MAC
(`30165138`), adattato alla geometria di questo segmento.

Dopo refill e reload si conservano 121 firme DRC per tipo, severità,
UUID e XY, 574 gruppi elettrici e 289 aperture su 189 reti con le
stesse coppie di isole. Passano 917 verifiche di continuità e quattro
del selettore USB. Il nuovo tratto appartiene al gruppo dei 21 pad
del ramo. Il confronto del PCB, esclusi i segmenti sostituiti, è
identico byte per byte e include i piani riempiti, i fori e i
componenti. Il rame allargato ha riferimento GND in tutti i 2.121
campioni su ciascuno di In1 e In4. I quattro via GND più vicini
conservano i rispettivi gruppi.

La resistenza stimata del tratto passa da 2,217 a 1,866 mΩ
(−15,8%) nel modello a striscia di rame da 35 µm a 20 °C. Restano
da verificare la caduta del rail sotto carico e il comportamento
termico. Le aperture restano 289 → 289. Chiusure candidate 0,
chiusure adottate 0. Il risultato è sottoposto all'integratore.

## Riproduzione

Dalla radice del feature, con KiCad 10 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-crossbar-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il file candidato è `run/refill-candidate/phy-joint.kicad_pcb`.
Geometria e UUID sono in [replay.py](replay.py). Hash e misure
sono in [evidence.json](evidence.json).
