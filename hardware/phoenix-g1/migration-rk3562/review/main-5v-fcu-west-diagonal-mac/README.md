# MAIN-5V-FCU-WEST-DIAGONAL-MAC

Su copia del checkpoint LCSC, la sezione centrale della pista +5V_MAIN
F.Cu `a74c3dfd-af36-45f7-a0e2-b8f98c3f7262` passa da 0,30 a 0,35 mm
per 0,396 mm, tra (29,48; 26,77) e (29,20; 27,05) mm. I raccordi
terminali conservano asse e larghezza. Esclusi i record della pista
suddivisa, i due PCB dopo refill sono identici byte per byte, compresi
i piani In1/In4, i componenti e i fori.

A 0,42 mm KiCad rileva 0,1753 mm di distanza dalla via GND
`ef591931-d1e4-45ee-bcc1-947a9209a148` contro 0,20 mm richiesti.
Il [rapporto della prova](rejected-coupon.json) conserva UUID e coordinate.

A 0,35 mm il PCB ricaricato conserva 121 firme DRC per tipo, severità,
UUID e posizione, 917 coppie del checkpoint, 4 coppie USB, 574 gruppi,
le connessioni delle quattro vie GND vicine e 289 aperture su 189 reti.
Le tre sezioni della pista risultano continue. Zero chiusure candidate
e adottate. Il modello a 20 °C con rame esterno da 35 µm stima
3,947 → 3,855 mΩ per l'intera diagonale. Corrente, temperatura e
comportamento sotto carico restano da misurare.

## Riproduzione

Il replay adatta quello di `8ca09368` e riusa KiCad 10.0.7 ARM64,
pcbnew e il verificatore USB del progetto. Due esecuzioni hanno
prodotto PCB ed evidenza identici byte per byte. Indicare una
directory di output nuova.

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
  hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-west-diagonal-mac/replay.py \
  /tmp/phoenix-west-diagonal-replay
```

PCB generato in `refill-candidate/phy-joint.kicad_pcb`. Passare
`0.42` come ultimo argomento per riprodurre la prova respinta.
Gli hash SHA-256 e i conteggi sono in [evidence.json](evidence.json).
