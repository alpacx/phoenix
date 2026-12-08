# MAIN-5V-FCU-SW-EXIT-MAC

Allargamento da 0,30 a 0,45 mm di +5V_MAIN su F.Cu, per 0,53 mm
fra (28,20; 33,05) e (28,20; 33,58) mm. Il segmento
`4ee8af9c-f342-4d97-8822-18fe7f6b03c4` mantiene l'UUID nella sezione
centrale. Due raccordi collineari da 0,10 mm mantengono gli estremi
originali a y32,95 e y33,68 mm. L'inviluppo del rame modificato rientra
nella prenotazione x27,92–28,48 e y32,67–33,96 mm.

Dopo refill e ricarica, la verifica testuale del PCB ammette
esclusivamente i tre segmenti del delta. I piani In1 e In4 sono
identici tra le due copie ricaricate. La via GND locale conserva
la sua isola. Il ramo modificato conserva la propria isola di 26 pad,
con i due nuovi raccordi elettricamente continui alla sezione centrale.
Le 574 isole dei pad, le 289 coppie di isole aperte su 189 reti,
le 121 firme DRC per tipo, severità, UUID e XY, le 917 coppie di layout
e le quattro verifiche USB sono conservate. Zero chiusure CAD e adottate.

Il modello a sezione rettangolare con rame da 35 µm a 20 °C stima
1,199 → 0,909 mΩ per il solo segmento (−24,2%). Lo spessore è
un'ipotesi di calcolo. Portata, caduta sotto carico, temperatura e
impedenza dei ritorni restano da qualificare.

## Riproduzione

Padre Git `59b9668f1cbd9d1a9d1485ba6e84e2edde606c67`, checkpoint
LCSC e hash del candidato in [evidence.json](evidence.json). Il replay adatta
[il precedente SW-FEED](https://github.com/alpacx/phoenix/commit/ae276612),
riusa l'audit Phoenix del selettore USB e usa
[DRC, refill e salvataggio nativi](https://docs.kicad.org/10.0/en/cli/cli.html#pcb-drc)
di KiCad 10.0.7 ARM64. Due esecuzioni hanno prodotto lo stesso rapporto e
lo stesso PCB byte per byte.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-sw-exit-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
