# MAIN-5V-IN2-SOUTH-SPAN-MAC

Sul checkpoint LCSC 8718a38e, la pista +5V_MAIN
`7fe965ae-82b8-4b8a-845c-654cf1fe7e69` passa da 0,80 a 0,95 mm
su 0,8005 mm di In2.Cu tra (56,08; 32,47) e (55,30; 32,65) mm.
Il tratto mantiene asse ed estremi. Il rame aggiunto rientra tra x54,70–56,70
e y31,95–33,15 mm. Il confronto dei PCB riempiti, tolti i tre segmenti del
candidato e il segmento originale, verifica l'identità di tutto il resto.

## Riproduzione

Dalla radice del feature branch, con KiCad 10.0.7 e il relativo Python:

```sh
kicad_py=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9
review=hardware/phoenix-g1/migration-rk3562/review/main-5v-in2-south-span-mac
dest=$(mktemp -d)
"$kicad_py" "$review/replay.py" "$dest/a"
"$kicad_py" "$review/replay.py" "$dest/b"
cmp "$dest/a/evidence.json" "$review/evidence.json"
cmp "$dest/a/refill-candidate/phy-joint.kicad_pcb" "$dest/b/refill-candidate/phy-joint.kicad_pcb"
```

Il replay adatta il controllo KiCad già consegnato in 15284831 e riusa
il verificatore di layout e selettore USB del progetto. Il PCB candidato
esce in `refill-candidate/phy-joint.kicad_pcb`. SHA-256 e conteggi sono
in [evidence.json](evidence.json).

## Esito dopo refill e ricarica

- 121 firme DRC conservate per categoria, severità, UUID e XY. Zero regressioni.
- 917 coppie del layout, quattro del selettore USB e 574 gruppi elettrici
  conservati. I tre segmenti risultano nello stesso gruppo del ramo +5V_MAIN.
- 289 aperture su 189 reti. Zero chiusure candidate e zero adottate.
- Piani In1.Cu e In4.Cu identici. Copertura di massa in 2121/2121 campioni
  per piano sulla fascia allargata e gruppi delle quattro vie GND vicine conservati.
- Resistenza DC stimata per i 2,668 mm della pista da 3,195 a 3,043 mΩ
  con rame interno da 18 µm a 20 °C. Restano da qualificare caduta sotto
  carico e comportamento termico sul prototipo.
