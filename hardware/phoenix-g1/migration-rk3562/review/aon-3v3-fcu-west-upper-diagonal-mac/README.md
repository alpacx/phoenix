# Diagonale +3V3_AON su F.Cu

Il candidato parte dal checkpoint LCSC, SHA-256
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Sostituisce il segmento `b71abff3-9c51-4a27-9e04-efe8a14cb815`
da (15,85 / 17,75) a (15,10 / 17,00) mm. Gli estremi e le spalle da
0,20 mm sono fissi. Due raccordi spostano l'asse di 28,3 µm verso
nord-est. Il tratto da (15,68 / 17,54) a (15,51 / 17,37) mm è largo
0,26 mm. Il delta di rame ricade in x15,30–15,85 e y17,22–17,75 mm.
La prima posa verso sud-ovest è stata scartata dopo una violazione
di distanza con l'oggetto `1746aa1e-2798-4bd8-91bf-d1287c789577`.

- Dopo refill e reload, tutte le 121 firme DRC coincidono per tipo,
  severità, UUID e posizione. Restano 289 collegamenti aperti su 189 reti.
- Verificate 917 coppie e quattro del selettore USB. I cinque tratti
  costituiscono un ramo continuo e i 574 gruppi elettrici e le 289
  coppie di isole aperte coincidono col padre.
- La comparazione del PCB serializzato conferma che tutto il rame
  esterno al lotto, i piani e i fori sono identici. Le isole delle
  quattro vie GND vicine sono conservate. In1.Cu e In4.Cu coprono tutti
  i 2121 campioni della fascia locale, prima e dopo.
- La resistenza geometrica del tratto è stimata da 2,612 a 2,533 mΩ
  (−3,02%) con rame uniforme da 35 µm a 20 °C. Caduta di tensione
  sotto carico e temperatura restano da qualificare.
- Zero chiusure candidate e zero adottate.

## Riproduzione

Il replay adatta il [lotto east vertical](https://github.com/alpacx/phoenix/tree/d656b6949c046bf0288922d0083446a44a122dfd/hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-east-vertical-mac).
Riusa il verificatore USB del progetto e il refill/DRC di KiCad 10.0.7.
Eseguire dalla root di un checkout del feature con il Python incluso
in KiCad sul Mac.

```sh
k=/Applications/KiCad/KiCad.app/Contents
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
review=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-west-upper-diagonal-mac
out="$(mktemp -d)/run"
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B "$review/replay.py" "$out"
cmp "$review/evidence.json" "$out/evidence.json"
```

Due esecuzioni su copie indipendenti hanno prodotto la stessa evidenza
e lo stesso PCB `refill-candidate/phy-joint.kicad_pcb`, SHA-256
`8c43eec8e2e1e6bfca49e9b0daba087c2a17b1ab1f5e5e103d7dcbd31430c75c`.
