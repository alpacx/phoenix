# VBUS_RAW sul checkpoint Ethernet RXD2

Coupon locale sul [checkpoint Ethernet RXD2](../../layout-eth-rxd2-strap.json).
La pista frontale tra il nodo C1901.1 e il banco di ingresso U24.9–13
mantiene il percorso di 2,159 mm e passa da 0,50 a 0,70 mm.
Rimuovendo il tratto su una copia, i cinque pad U24 rimangono nello stesso
gruppo ma perdono il collegamento a J1. La resistenza geometrica del tratto
a 20 °C con rame nominale da 35 µm scende da 2,127 a 1,519 mΩ, pari a 1,823 mV
stimati in meno a 3 A. Restano da qualificare i transitori, la caduta
complessiva sotto carico, il riscaldamento e l'ESD. [Verifica](verification.json)

I piani GND In1 e In4 conservano esattamente i poligoni. La proiezione del
tratto finale su In1 ha 0,09665 mm² di vuoto su 1,89665 mm².
Il DRC mantiene 121 firme `via_dangling` e 292 unioni aperte su 190 reti.
La copia ricaricata con il selettore verifica 914 coppie di layout e quattro
del selettore. La prova di preservazione conserva 2.008 istanze di pad,
8.813 piste e vie e 140 gruppi fisici del checkpoint padre.
[Checkpoint](../../layout-eth-rxd2-usb-vbus-width.json) · [DRC](drc.json) · [Selettore](usb.json)

Dalla root del repository, con Python KiCad 10 e NumPy

```sh
KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/widen_vbus.py" --parent layout-eth-rxd2-strap.json --name eth-rxd2-usb-vbus-width
```
