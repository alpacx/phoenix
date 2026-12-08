# Raccordo nord-ovest +3V3_AON su F.Cu

Il candidato parte dal checkpoint LCSC, SHA-256
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Riposa il segmento `9427caa1-6dc0-4720-ae12-726595dd606f` fra
(5,65 / 3,50) e (5,15 / 3,50) mm. Gli estremi e le spalle da
0,20 mm restano fissi. Due raccordi spostano l'asse di 15 µm verso
sud. Il tratto da (5,50 / 3,515) a (5,30 / 3,515) mm è largo
0,24 mm. Tutto il delta di rame ricade in x5,15–5,65 e
y3,34–3,64 mm.

- Dopo refill e reload, tutte le 121 firme DRC coincidono per tipo,
  severità, UUID e posizione. Restano 289 collegamenti aperti su 189 reti.
- Verificate 917 coppie e quattro del selettore USB. I cinque tratti
  costituiscono un ramo continuo verso i 21 pad preesistenti. Coincidono
  anche i 574 gruppi elettrici e le 289 coppie di isole aperte.
- Il confronto dopo serializzazione conferma l'identità di tutto il rame
  esterno al lotto, inclusi piani e fori. Le isole delle quattro vie GND
  vicine coincidono. In1.Cu e In4.Cu coprono tutti i 2121 campioni della
  fascia locale, prima e dopo.
- La resistenza geometrica del tratto è stimata da 1,231 a 1,167 mΩ
  (−5,25%) con rame uniforme da 35 µm a 20 °C. Restano da qualificare
  la caduta sotto carico e la temperatura.
- Zero chiusure candidate e zero adottate.

## Riproduzione

Il replay adatta il [lotto ovest superiore](https://github.com/alpacx/phoenix/tree/95abf3bd0fecb7251a2287ad458d1aa7f14baa07/hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-upper-diagonal-mac).
Riusa il verificatore USB del progetto e il refill/DRC di KiCad 10.0.7.
Eseguire dalla root del feature con il Python incluso in KiCad sul Mac.

```sh
k=/Applications/KiCad/KiCad.app/Contents
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
review=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-nw-bridge-mac
out="$(mktemp -d)/run"
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$review/replay.py" "$out"
cmp "$review/evidence.json" "$out/evidence.json"
```

Il PCB ricaricato è disponibile in `$out/refill-candidate/phy-joint.kicad_pcb`.
