# AON-3V3-IN3-SOUTH-MAC

Sul checkpoint LCSC `8718a38e`, il tratto centrale della pista
`b6b16073-c0ad-4b13-89a4-b506604e67b8` di +3V3_AON su In3.Cu passa da
0,20 a 0,35 mm per 2,70 mm, da x10,05 a x12,75 a y25,60 mm. Il raccordo
conserva asse, estremi e lunghezza originale di 6,30 mm. Il refill conserva
la geometria dei piani e il confronto integrale conferma che la modifica
è circoscritta ai segmenti del raccordo.

La prima posa, da x10,05 a x14,20 mm, lasciava 0,125 mm di distanza dalla
via VBUS_PROTECTED `13b3d7d3-d2f9-432c-adc7-5b58f053fd28` a
(13,20; 25,00), a fronte di 0,200 mm richiesti. La posa finale termina
prima della via e conserva il tratto da 0,20 mm vicino all'ostacolo.

## Riproduzione

Dalla radice del feature branch con KiCad 10.0.7 e il relativo Python:

```sh
kicad_py=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9
review=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-south-mac
dest=$(mktemp -d)
"$kicad_py" "$review/replay.py" "$dest/a"
"$kicad_py" "$review/replay.py" "$dest/b"
cmp "$dest/a/evidence.json" "$review/evidence.json"
cmp "$dest/a/evidence.json" "$dest/b/evidence.json"
cmp "$dest/a/refill-candidate/phy-joint.kicad_pcb" "$dest/b/refill-candidate/phy-joint.kicad_pcb"
```

Il replay adatta il controllo KiCad del lotto `8a4b7454` e riusa il
verificatore di layout e selettore USB del progetto. Gli hash sono in
[evidence.json](evidence.json).

## Esito dopo refill e ricarica

- 121 firme DRC preservate per categoria, severità, UUID e XY. Zero
  nuove violazioni e 289 aperture su 189 reti.
- 917 coppie del layout, quattro del selettore USB, 574 gruppi elettrici e
  289 coppie aperte fra isole preservate. I raccordi modificati sono
  continui con i 21 pad del gruppo +3V3_AON originale.
- Piani GND In1.Cu e In4.Cu identici, 2.121/2.121 campioni coperti per
  piano sulla fascia allargata e gruppi di quattro via GND preservati.
- Resistenza DC stimata per i 6,30 mm da 30,170 a 24,629 mΩ, con rame
  da 18 µm a 20 °C. Restano da qualificare caduta sotto carico,
  transitori e comportamento termico sul prototipo.
- Zero chiusure candidate e zero chiusure adottate.
