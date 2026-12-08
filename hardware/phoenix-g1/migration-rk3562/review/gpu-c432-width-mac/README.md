# GPU-C432-WIDTH-MAC

Il candidato allarga da 0,50 a 0,54 mm il segmento VDD_GPU su F.Cu
fra (70,075; 8,125) e (71,400; 6,800) mm. Il raccordo lungo 1,874 mm
appartiene al banco C432–C442. Il confronto integrale tra i due file
dopo refill, riapplicando la larghezza del padre, dà parità byte per byte.
Anche il rame di massa e i piani In1/In4 risultano identici.

Le pose da 0,65 e 0,75 mm producono una violazione ciascuna verso la via
+3V3_IO `e74f35bd-03e8-47ff-b0a7-122ef726ecf9` a (71,900; 7,400) mm.
Le distanze DRC rilevate sono rispettivamente 0,1528 e 0,1028 mm, contro
0,2000 mm richiesti. Per 0,54 mm la geometria a parità di asse implica
circa 0,2078 mm in quel punto. Il DRC sul candidato salvato e riaperto
conserva tutte le 121 firme per tipo, severità, UUID e posizione,
oltre alle 289 aperture su 189 reti.

Il candidato conserva le 917 coppie del checkpoint e le quattro del
selettore USB. Dopo refill e reload, C432.1 e C442.1 condividono il
gruppo VDD_GPU che include il segmento. C432.2 e C442.2 conservano
il gruppo di ritorno GND, isolato dal gruppo VDD_GPU. Il saldo è di
zero chiusure candidate e zero adottate.

La resistenza stimata del tratto passa da 1,846 a 1,709 mΩ (−7,4%),
per rame rettangolare da 35 µm a 20 °C. Caduta complessiva, corrente
e temperatura del banco restano da qualificare fisicamente.

## Riproduzione

Il replay adatta il controllo già usato per J3-5V-SPOKES-MAC e riusa
pcbnew, kicad-cli e il verificatore Phoenix di continuità con selettore
USB. Eseguire dalla root del feature su macOS con KiCad 10.0.7.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/gpu-c432-width-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il PCB candidato è in `run/refill-candidate/phy-joint.kicad_pcb`.
Per ripetere una posa respinta, passare `0.65` o `0.75` come secondo
argomento e consultare `candidate/drc.json`. Il replay si ferma alla
regressione DRC. Gli hash completi sono in [evidence.json](evidence.json).
