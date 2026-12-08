# ADDON-5V-IN3-J3-BRANCH-MAC

Sul checkpoint LCSC del padre Git `8e12d363a647a70dcb7c8258d0c97e9122c37757`,
il tratto diagonale +5V_ADDON su In3.Cu da (62,65 mm, 3,50 mm) a
(63,80 mm, 4,65 mm) passa da **0,80 a 1,20 mm**. Il suo UUID è
`5543923b-2f16-41c2-a6bd-1d78a6d7d9ca`. La prova usa KiCad 10.0.7,
il replay Mac del lotto B.Cu e il verificatore Phoenix già usato per il
checkpoint LCSC. Gli hash della scheda e i conteggi sono in
[evidence.json](evidence.json).

Dopo refill e ricarica, riportando quella sola larghezza a 0,80 mm, il
file coincide byte per byte con il padre preparato allo stesso modo.
La verifica comprende fori, land, altri tratti e rame dei piani In1/In4.
Si conservano 121 firme DRC per tipo, severità, UUID e XY, e 289 aperture
su 189 reti. Il verificatore conferma 917 coppie del checkpoint e quattro
del selettore USB. Il tratto appartiene all'isola +5V_ADDON che unisce
U8101.5, C8102.1 e gli otto pad di alimentazione J3. I sei pad GND di J3
conservano la propria isola di ritorno, elettricamente separata dal rail.
Zero chiusure candidate e zero adottate.

Per il solo tratto di 1,626 mm, il modello a sezione rettangolare con rame
da 35 µm e resistività a 20 °C stima **1,001 → 0,668 mΩ** (−33%).
Corrente, temperatura e tolleranze di fabbricazione restano da qualificare.

## Riproduzione

Dalla root del feature, con KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/addon-5v-in3-j3-branch-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il candidato è in `run/refill-candidate/phy-joint.kicad_pcb`. Due
esecuzioni hanno prodotto lo stesso file PCB e la stessa evidenza.
