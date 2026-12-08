# AON-3V3-FCU-WEST-MIDDLE-MAC

Sul checkpoint LCSC 8718a38e, il millimetro centrale della pista F.Cu
+3V3_AON fra (11,20; 15,15) e (10,20; 15,15) passa da 0,20 a 0,26 mm.
I raccordi alle estremità mantengono larghezza e asse originari. La prova
a 0,30 mm ha prodotto una distanza di 0,18 mm da R604.2 (CC_OUT2_N,
UUID 4d0abfae-3650-4e8a-8635-855fa6359033, a 11,01; 14,50),
contro il minimo DRC di 0,20 mm.

Dopo il refill e la ricarica, la variante a 0,26 mm conserva 121 firme
DRC per tipo, severità, UUID e XY, 289 aperture su 189 reti e tutti
i 574 gruppi elettrici. Passano 917 controlli di continuità e i quattro
del selettore USB. I due nuovi segmenti sono continui con il ramo
originario e con i suoi 21 pad. Geometria GND invariata, quattro vie GND
vicine con connettività invariata e 2121/2121 campioni coperti su ciascuno
degli strati In1 e In4.

Il modello resistivo del solo tratto da 1,70 mm stima 4,187 → 3,619 mΩ
a 20 °C con rame uniforme da 35 µm. La stima riguarda la resistenza DC
della pista. La qualifica elettrica sul prototipo resta aperta.
Chiusure sul candidato 0, chiusure adottate 0. Ore effettive non misurate.

## Riproduzione

Eseguire dal checkout del feature con KiCad 10 su macOS. Il replay
riprende la verifica KiCad/pcbnew del lotto AON-3V3-FCU-WEST-STRAIGHT-MAC
(bc4aeba7) e usa gli strumenti di continuità e merge USB del progetto.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-middle-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay hanno prodotto lo stesso hash del candidato
`run/refill-candidate/phy-joint.kicad_pcb`. Hash e misure sono in
[evidence.json](evidence.json).
