# MAIN-5V-FCU-SW-TAIL-MAC

Il segmento +5V_MAIN F.Cu `1b395697-f31f-4f43-848c-6a0fb6547736`,
lungo 0,55 mm fra (28,77 / 34,25) e (28,77 / 34,80) mm, passa da
0,30 a 0,45 mm. Il rame candidato rientra in x28,545–28,995 e
y34,025–35,025 mm, entro la prenotazione.

Il confronto testuale dei PCB dopo refill e ricarica ammette la sola
variazione di larghezza. I piani In1 e In4 sono identici e la via
GND locale conserva la propria isola. Il ramo conserva 26 pad e il
confronto globale conserva 574 gruppi elettrici, 289 aperture su 189 reti
e 121 firme DRC per tipo, severità, UUID e posizione. Superate 917
verifiche di layout e quattro del selettore USB. Zero chiusure.

Con una sezione rettangolare di rame da 35 µm a 20 °C, la stima
sul tratto scende da 0,903 a 0,602 mΩ. Portata, temperatura, caduta di
tensione sotto carico e impedenza dei ritorni richiedono qualifica.

## Riproduzione

Padre Git `27a4890992ad1f1f4fa1ebc7b5140ac2716a3341`.
Il replay adatta il [lotto SW-EXIT](https://github.com/alpacx/phoenix/commit/661bff238f40bfd016c70e4e79fb72368fc690ef),
usa KiCad 10.0.7 ARM64 per refill, DRC e connettività e riusa l'audit
Phoenix del selettore USB. Due esecuzioni hanno prodotto lo stesso
PCB e la stessa evidenza byte per byte. Gli hash del padre LCSC e del
PCB candidato sono in [evidence.json](evidence.json).

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-sw-tail-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
