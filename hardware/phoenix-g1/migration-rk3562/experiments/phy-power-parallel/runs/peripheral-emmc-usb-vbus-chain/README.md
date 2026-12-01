# Rami VBUS del checkpoint eMMC

Il [coupon](../../layout-peripheral-emmc-usb-vbus-chain.json) parte dal
[checkpoint eMMC](../../layout-peripheral-rxd0-emmc-vccq.json). Allarga su
F.Cu due tratti da 0,50 a 0,70 mm, senza cambiare percorso o forature.

| Rete | Tratto verificato con taglio | Lunghezza | Resistenza stimata prima → dopo |
| --- | --- | --- | --- |
| VBUS_RAW | Nodo C1901.1 verso U24.9–13 | 2,159 mm | 2,127 → 1,519 mΩ |
| VBUS_PROTECTED | U24.4–8 verso il nodo C1902.1 | 1,600 mm | 1,576 → 1,126 mΩ |

I tagli separano il rispettivo gruppo U24 dall'ancora mantenendo continui
i cinque pad del gruppo. La somma delle resistenze geometriche dei due
tratti scende da 3,703 a 2,645 mΩ, pari a circa 3,17 mV a 3 A nello
scenario a 20 °C con rame nominale da 35 µm. Il calcolo riguarda i soli
tratti allargati. Un terzo tratto provato presso U15.3/4, lungo 1,070 mm,
a 0,70 mm scendeva a 0,150 mm da U15.9 GND contro 0,200 mm richiesti e
rimane alla larghezza di partenza. [Verifica](verification.json)

I poligoni GND In1 e In4 sono identici al checkpoint eMMC. In1 copre
interamente il nuovo VBUS_PROTECTED. Il tratto VBUS_RAW mantiene
0,09665 mm² di vuoto sotto 1,89665 mm² complessivi. Restano 290 unioni
aperte su 190 reti e le stesse 121 firme `via_dangling`. Il selettore
verifica 916 coppie di layout e quattro proprie sulla copia ricaricata.
Preservati 2.008 pad, 8.834 piste e vie e 140 gruppi fisici.
La qualifica resta aperta per la corrente, il riscaldamento, i transitori
e la protezione ESD. [DRC](drc.json) · [Selettore](usb.json)

Dalla root del repository, con Python KiCad 10 e NumPy

```sh
KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/widen_vbus_chain.py"
```
