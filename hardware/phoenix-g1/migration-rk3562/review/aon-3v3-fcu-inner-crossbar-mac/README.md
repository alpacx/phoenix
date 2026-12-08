# Riposa della traversa interna +3V3_AON su F.Cu

Il candidato parte dal checkpoint LCSC `8718a38e`. Sul tratto
`8b5c238e-8f1f-418c-b7ac-422bd1feb3d6`, fra (15,10; 17,00)
e (13,40; 17,00) mm, la sezione centrale passa da 0,20 a 0,28 mm
per 0,290 mm e si sposta di +45 µm in Y. Le spalle e i raccordi
a 45° mantengono 0,20 mm. La modifica è nella finestra prenotata
x14,46–15,19 y16,80–17,20 mm. La posa iniziale, con +25 µm in Y
e sezione larga fino a x14,965 mm, lasciava 0,1994 mm
dall'oggetto `a8f2e615-3c10-489c-a0c0-062068c016e4` presso
(15,10; 16,40) mm, contro i 0,2000 mm prescritti. È stata scartata.

Dopo il refill e il reload, KiCad ritrova le stesse 121 firme DRC
per tipo, severità, UUID e XY. Le stesse 289 coppie di isole
restano aperte su 189 reti. Sono conservati i 574 gruppi elettrici e
verificate 917 coppie del layout e quattro del selettore USB.
I cinque tratti del candidato appartengono allo stesso gruppo
dei pad preesistenti. I poligoni riempiti coincidono, le quattro vie
GND più vicine conservano la connettività e In1 e In4 coprono ciascuno
2.121 campioni su 2.121 sotto la sezione allargata.

La lunghezza sale da 1,700 a 1,737 mm. La resistenza DC stimata
scende da 4,187 a 4,075 mΩ (−2,68%) con rame uniforme da 35 µm a
20 °C. La stima esclude transizioni, transitori e riscaldamento.
La qualifica elettrica sul banco rimane aperta. Chiusure candidate
e adottate pari a zero.

## Riproduzione

Il replay adatta quello di `988258b0` e riusa pcbnew, il DRC nativo
e la verifica USB esistente. Da un checkout completo del feature con
KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-inner-crossbar-mac
export KICAD10_FOOTPRINT_DIR="$k/SharedSupport/footprints"
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Due replay indipendenti generano PCB identici byte per byte.
Il PCB candidato è in `run/refill-candidate/` e il suo SHA-256
è registrato in `evidence.json`.
