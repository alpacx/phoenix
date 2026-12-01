# VBUS a larghezza graduata sul checkpoint Ethernet CFG_EXT

Il [coupon](../../layout-eth-cfg-ext-usb-vbus-shoulder.json) parte dal
[checkpoint Ethernet CFG_EXT](../../layout-eth-cfg-ext.json) e riapplica
l'allargamento dei due tratti critici presso U24. Aggiunge un raccordo
a due larghezze sul tratto VBUS_PROTECTED fra il nodo a (3,98 mm, 32,25 mm)
e la piazzola U15.4.

| Tratto | Lunghezza e larghezza | Resistenza geometrica prima → dopo |
| --- | --- | --- |
| VBUS_RAW verso U24.9–13 | 2,159 mm a 0,70 mm | 2,127 → 1,519 mΩ |
| VBUS_PROTECTED da U24.4–8 | 1,600 mm a 0,70 mm | 1,576 → 1,126 mΩ |
| VBUS_PROTECTED verso U15.3/4 | 0,870 mm a 0,70 mm e 0,200 mm a 0,50 mm | 1,054 → 0,809 mΩ |

I valori assumono rame nominale da 35 µm a 20 °C. Sul terzo tratto la
distanza da U15.9 GND misura 0,350 mm dalla sezione da 0,70 mm e 0,250 mm
dal collo da 0,50 mm. Sullo stesso tratto, il precedente tentativo da
0,70 mm per tutta la lunghezza scendeva a 0,150 mm e violava la regola da
0,200 mm. Il taglio di entrambe le sezioni del nuovo raccordo separa
U15.3/4 da C1902.1, mantenendo uniti i due pin di U15. Il taglio della sola
sezione larga mantiene continuità con il ramo adiacente dello stesso net.
Per questo la tabella riporta solo il rapporto lunghezza/larghezza delle
sezioni, mentre caduta complessiva e ripartizione delle correnti
richiedono un modello del percorso effettivo e misure. [Verifica](verification.json)

In1 e In4 mantengono gli stessi poligoni. La proiezione del raccordo
verso U15 ha 0,04566 mm² di vuoto su 1,03378 mm². Il DRC conserva le
121 firme preesistenti e le 289 unioni aperte su 189 reti. La prova
sulla copia ricaricata verifica 917 coppie di layout e quattro proprie
del selettore. Preservati 2.008 pad, 8.892 piste e vie e 141 gruppi
fisici. Corrente, transitori, temperatura e protezione ESD restano
da verificare sul prototipo. [DRC](drc.json) · [Selettore](usb.json)

Dalla root, con Python KiCad 10 e NumPy

```sh
KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/widen_vbus_chain.py" --parent layout-eth-cfg-ext.json --name eth-cfg-ext-usb-vbus-shoulder --u15-shoulder
```

KiCad assegna un nuovo UUID al collo da 0,50 mm a ogni rigenerazione.
Rapporti e checkpoint riportano l'hash del PCB effettivamente verificato.
