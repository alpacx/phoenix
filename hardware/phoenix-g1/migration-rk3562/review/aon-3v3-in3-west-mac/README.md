# AON-3V3-IN3-WEST-MAC

Sul checkpoint LCSC 8718a38e, la pista +3V3_AON In3.Cu
`4751da88-8168-4c21-a4b9-3351ee296646` passa da 0,20 a 0,35 mm
per 1,00 mm a x9,85, fra y18,55 e y19,55 mm. Il rame aggiunto rientra
nel perimetro prenotato. Gli estremi del tratto originale e il suo asse
sono conservati. Il confronto integrale dopo refill, esclusi i segmenti
del raccordo, verifica l'identità di tutto il resto del PCB.

La prima posa allargava 4,50 mm fra y16,50 e y21,00. A 0,35 mm il DRC
ha misurato 0,175 mm dalla via VBUS_RAW a (9,20; 17,90) e 0,150 mm
dalla via GND a (9,30; 20,30), a fronte di 0,200 mm richiesti.
La posa finale concentra l'allargamento tra gli ostacoli.

## Riproduzione

Dalla radice del feature branch con KiCad 10.0.7 e il relativo Python:

```sh
kicad_py=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9
review=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-west-mac
dest=$(mktemp -d)
"$kicad_py" "$review/replay.py" "$dest/a"
"$kicad_py" "$review/replay.py" "$dest/b"
cmp "$dest/a/evidence.json" "$review/evidence.json"
cmp "$dest/a/refill-candidate/phy-joint.kicad_pcb" "$dest/b/refill-candidate/phy-joint.kicad_pcb"
```

Il replay adatta il controllo KiCad del lotto 3560907c e riusa il
verificatore di layout e selettore USB del progetto. Entrambi i replay
hanno generato un PCB e un report identici. Hash e conteggi sono
in [evidence.json](evidence.json).

## Esito dopo refill e ricarica

- 121 firme DRC preservate per categoria, severità, UUID e XY.
  Zero regressioni e 289 aperture su 189 reti.
- 917 coppie del layout, quattro del selettore USB, 574 gruppi elettrici
  e 289 coppie aperte fra isole preservate. I raccordi nuovi risultano
  continui con i 21 pad del gruppo +3V3_AON originale.
- Piani In1.Cu e In4.Cu identici. Copertura GND in 2121/2121 campioni
  per piano sulla fascia allargata e gruppi di quattro via GND conservati.
- Resistenza DC stimata per i 7,20 mm della pista da 34,480 a 32,428 mΩ,
  con rame da 18 µm a 20 °C. Restano da qualificare caduta sotto carico,
  transitori e comportamento termico sul prototipo.
- Zero chiusure candidate e zero adottate.
