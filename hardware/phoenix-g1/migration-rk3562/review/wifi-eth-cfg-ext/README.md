# Wi-Fi locale sul checkpoint ETH_CFG_EXT

Le prove partono da `layout-eth-cfg-ext.json`, SHA-256
`dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
Il checkpoint è stato consultato in sola lettura. Il DRC su una copia
privata conserva le 121 firme `via_dangling`, 289 unioni aperte su 189
reti e 917 coppie del layout più quattro del selettore USB.

- **SDIO senza vie.** È stata esaminata la tasca posteriore davanti
  a U25.15–19 usando le traiettorie raggiungibili al di fuori del
  courtyard di U25. Quattro pull-up esistenti sono stati valutati sul
  retro nella finestra x = 61,80–64,57 mm e y = 26,55–27,73 mm.
  Per ciascun pull-up si trovano 288 pose con ingombro libero.
  In tutte le pose i land interferiscono con la via e i segmenti
  esistenti di PHY_RXD1. Il rame Ethernet è rimasto fermo.
- **Clock con due transizioni.** È stata cercata una coppia di vie
  ordinarie da 0,45/0,20 mm per trasferire insieme XIN e XOUT entro
  la proiezione del modulo. Liberare su una copia il ramo VBAT locale
  e C2002 lascia 16 siti locali per ciascun terminale con guardia di
  0,35 mm. Distanza massima fra i centri dei siti 0,14577 mm, contro
  0,65 mm richiesti fra due diametri da 0,45 mm con distanza rame
  da 0,20 mm. La guardia di 0,50 mm lascia zero siti locali per
  entrambi i terminali. I siti XOUT fuori dalla proiezione non
  costituiscono una coppia locale.

Nessun nuovo rame è stato adottato. Le pose e le transizioni al di
fuori delle finestre esaminate rimangono aperte. Le guardie delle vie
sono parametri della ricerca. Le regole del progetto sono invariate.

Per riprodurre da un checkout che contiene il checkpoint accettato,
con Python di KiCad 10 e NumPy:

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
review=hardware/phoenix-g1/migration-rk3562/review/wifi-eth-cfg-ext
pcb="$layout/runs/eth-cfg-ext/phy-joint.kicad_pcb"
"$KICAD_PY" -B "$review/pocket.py" "$pcb" "$review/pocket.json"
"$KICAD_PY" -B "$review/clock_transfer.py" "$pcb" "$review/clock-transfer.json"
"$KICAD_PY" -B "$review/verify.py" "$layout/layout-eth-cfg-ext.json" "$review/verification.json"
```
