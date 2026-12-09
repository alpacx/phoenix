# AON-3V3-IN3-WEST-DIAGONAL-MAC

Su copia privata del checkpoint LCSC `8718a38e`, la sezione centrale della
pista +3V3_AON In3.Cu `84c6573b-c41f-4cea-a623-c081807a1944` passa da
0,20 a 0,30 mm per 0,424 mm. La nuova diagonale va da (8,93; 16,53)
a (8,63; 16,83) mm e si sposta di 0,028 mm riducendo sia x sia y tramite
due raccordi da 0,20 mm. Gli estremi originali rimangono a (9,20; 16,30)
e (8,40; 17,10) mm. Il rame aggiunto rientra nella finestra prenotata.

Una posa di prova spostata nel verso opposto ha lasciato 0,1765 mm dalla
via USB_CC1 (9,30; 17,00), contro i 0,20 mm richiesti. La posa consegnata
supera il confronto DRC dopo refill e ricarica. Conserva le 121 firme
per tipo, severità, UUID e XY, i 574 gruppi di rame e le 289 aperture su
189 reti, confrontate anche per coppia di isole. Il confronto del PCB
normalizzato, esclusi i soli segmenti modificati, conferma che i piani
di massa coincidono. Le quattro vie GND vicine mantengono le proprie
isole e il ramo riposato conserva tutti i 21 pad preesistenti. Sul
candidato ricaricato sono verificate 917 coppie di layout e quattro del
selettore USB. Zero chiusure candidate e zero adottate.

La resistenza DC locale stimata passa da 5,418 a 4,853 mΩ (−10,4%),
con modello a striscia, rame interno da 18 µm e temperatura di 20 °C.
Portata, comportamento termico e impedenza del ritorno richiedono
qualifica fisica.

## Riproduzione

Il replay adatta la verifica del lotto west riser `42c99639`, che
riusa pcbnew, KiCad CLI e i controlli di connettività Phoenix. Da un
checkout del feature su macOS con KiCad 10.0.7:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-west-diagonal-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due esecuzioni hanno prodotto PCB ed evidenza identici byte per byte.
Il PCB generato è in `run/refill-candidate/phy-joint.kicad_pcb`. Gli
hash completi sono in [evidence.json](evidence.json).
