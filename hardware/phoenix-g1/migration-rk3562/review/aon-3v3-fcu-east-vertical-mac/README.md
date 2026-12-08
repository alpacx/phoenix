# +3V3_AON sul fronte a x24,8 mm

Il candidato parte dal checkpoint LCSC, SHA-256
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
L'intervento riguarda il solo segmento F.Cu
`948dca47-f4ff-436b-8f66-d68dcc04222b`, da (24,8 / 18,75) a
(24,8 / 20) mm. Gli estremi e le spalle da 0,20 mm sono fissi. Due
raccordi a 45° spostano l'asse di 35 µm verso est. La sezione centrale
larga 0,26 mm si estende da (24,835 / 18,975) a (24,835 / 19,425) mm.
Il rame modificato ricade in x24,55–25,05 e y18,80–19,60 mm.

Il PCB candidato dopo refill ha SHA-256
`abe40add3178f42edade6871b74aae503b6cd02d2303e83d006244f581fe85b4`.
Il confronto del PCB serializzato, esclusi i cinque tratti del lotto,
conferma l'identità di tutto il resto, inclusi fori e piani In1/In4.

- 121 firme DRC preesistenti conservate per tipo, severità, UUID e XY.
- 917 coppie di layout e quattro del selettore USB verificate. Identici
  574 gruppi elettrici e 289 coppie di isole aperte su 189 reti.
- Continuità dei cinque tratti e dei quattro via GND vicini verificata
  sul PCB ricaricato. La copertura sotto la sezione centrale passa da
  831/2121 a 850/2121 campioni su ciascuno dei due piani. La copertura
  locale resta parziale. Il campionamento è un controllo geometrico.
- Resistenza geometrica stimata del tratto da 3,079 a 2,894 mΩ
  (−5,99%) con rame uniforme da 35 µm a 20 °C. Restano da qualificare
  caduta di tensione e temperatura nelle condizioni d'uso.
- Zero chiusure candidate e zero adottate. Integrazione a cura
  dell'integratore.

## Riproduzione

Il replay adatta il [lotto west short shelf](https://github.com/alpacx/phoenix/tree/e3aca30faa35aaf4e0cab573a2abba3e7b553035/hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-short-shelf-mac)
e riusa le verifiche di progetto e il refill/DRC nativo di KiCad 10.0.7.
Eseguire dalla root del feature con il Python incluso in KiCad sul Mac.

```sh
k=/Applications/KiCad/KiCad.app/Contents
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
review=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-east-vertical-mac
out="$(mktemp -d)/run"
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$review/replay.py" "$out"
cmp "$review/evidence.json" "$out/evidence.json"
```

Due esecuzioni su copie indipendenti producono lo stesso PCB
`refill-candidate/phy-joint.kicad_pcb` e la stessa evidenza.
