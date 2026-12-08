# AON-3V3-IN3-WEST-RISER-MAC

Su copia del checkpoint LCSC `8718a38e`, la sezione centrale della pista
`9f46061a-8b83-41d2-ae7d-992c4e0f652e` (+3V3_AON, In3.Cu) passa da x9,20
a x9,23 mm. Il tratto da y15,01 a y15,79 mm passa da 0,20 a 0,30 mm.
Due raccordi diagonali a 45° larghi 0,20 mm collegano le spalle esistenti.

Dopo refill e ricarica, la sottrazione delle sole piste modificate
restituisce lo stesso PCB normalizzato, compresi i poligoni di massa.
Si conservano 121 firme DRC per tipo, severità, UUID e XY, 574 gruppi
di rame, le isole delle 289 aperture su 189 reti e la connettività
delle quattro vie GND vicine. Verificate 917 coppie di layout e quattro
del selettore USB. Zero chiusure candidate e zero adottate.

La resistenza DC locale stimata passa da 8,620 a 7,494 mΩ, con modello a
striscia rettangolare, rame interno da 18 µm e temperatura di 20 °C.
Portata, comportamento termico e impedenza del ritorno richiedono
qualifica fisica.

## Riproduzione

Il replay riusa pcbnew, KiCad CLI e le verifiche di connettività Phoenix.
Da un checkout del feature su macOS con KiCad 10.0.7:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-west-riser-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il PCB risultante è in `run/refill-candidate/phy-joint.kicad_pcb`.
Due esecuzioni hanno prodotto PCB ed evidenza identici byte per byte.
L'hash completo del PCB è in [evidence.json](evidence.json).
