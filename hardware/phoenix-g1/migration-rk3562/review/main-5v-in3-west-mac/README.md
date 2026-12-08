# MAIN-5V-IN3-WEST-MAC

Su copia privata del checkpoint LCSC, il tratto +5V_MAIN In3.Cu
`c5586bac-e5dd-4080-bf24-224ed4e8a94f` conserva la sezione da 1,50 mm e gli
estremi (9,40; 34,55) e (13,05; 34,55) mm. Due raccordi a 45° portano il
tratto centrale da y34,55 a y34,75 mm. La distanza misurata sulle
geometrie native KiCad dal segmento centrale a USB_POWER_FAULT_N
`e843eae0-c168-4868-bd9c-d6d96e4782e1` passa da 0,200 a 0,400 mm.
La misura riguarda il tratto centrale. I raccordi alle estremità
restano soggetti al DRC a 0,200 mm.

La prova da 1,80 mm ad asse fisso è respinta dal DRC. La clearance
scende a 0,050 mm verso due piste USB_POWER_FAULT_N
(`92fd769a-0413-45b9-95c1-7f37ecc229d6` ed `e843eae0-c168-4868-bd9c-d6d96e4782e1`).

Dopo refill e ricarica, 121 firme DRC per tipo, severità, UUID e XY
coincidono. Restano 289 aperture su 189 reti. Il verificatore conserva
917 coppie e quattro collegamenti del selettore USB. I tre segmenti
appartengono alla stessa isola +5V_MAIN, con gli stessi 26 pad del
padre. Rimossi dal confronto i soli record della riposa, il resto del
PCB coincide byte per byte, compresi i piani In1/In4. Coincide anche
l'isola della via GND locale, isolata da +5V_MAIN.

Il tratto cresce da 3,650 a 3,816 mm. Il modello rettangolare a 20 °C
con rame nominale da 35 µm stima 1,199 → 1,253 mΩ. La caduta sotto
carico, il comportamento termico e l'accoppiamento USB restano da
qualificare sulla scheda fisica. Zero chiusure candidate e adottate.

## Riproduzione

Padre Git `1c328a1c359dc978ae1d2cc34ea55ea11429b5e4`. Il replay
riusa pcbnew e kicad-cli 10.0.7, il verificatore Phoenix e la procedura
di MAIN-5V-FCU-MID-MAC. Dalla root del feature su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-in3-west-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
