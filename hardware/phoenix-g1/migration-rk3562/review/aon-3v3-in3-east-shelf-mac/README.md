# +3V3_AON su In3 presso (23,70; 18,75)

Sul checkpoint LCSC 8718a38e la sezione centrale del tratto
`a1379d53-f22c-4151-bad3-72ffd9257153` è larga 0,20 mm. La variante posa
1,11 mm di rame largo 0,35 mm a y18,77, con due raccordi diagonali da
0,20 mm. Gli estremi restano a (22,70; 18,75) e (24,80; 18,75).
Il rame modificato ricade in x22,90–24,50 e y18,45–19,05 mm.

Il confronto del PCB dopo refill e ricarica conferma la conservazione
di tutto il resto, compresi vie, piazzole e poligoni di ritorno In1/In4.
Le quattro vie GND più vicine conservano i propri gruppi elettrici e
restano isolate da +3V3_AON. Il ramo conserva 21 pad e tutti i nuovi
segmenti partecipano al suo gruppo. Si conservano 574 gruppi elettrici,
917 coppie del layout e quattro del selettore USB. Il DRC KiCad 10.0.7
conserva 121 firme del checkpoint per tipo, UUID e XY. Le 289 aperture
su 189 reti conservano le stesse coppie di isole elettriche fra padre e variante
dopo refill. KiCad può scegliere oggetti diversi come estremi del
marcatore di apertura nella stessa isola. Saldo del lotto di 0 chiusure candidate e 0 adottate.

Per il solo tratto, il modello a sezione rettangolare con rame interno
da 18 µm a 20 °C stima 10,057 → 7,858 mΩ (−21,86%). La lunghezza passa
da 2,100 a 2,117 mm e la larghezza minima resta 0,20 mm. Corrente
ammissibile, caduta sotto carico e risposta transitoria richiedono
qualifica fisica.

## Riproduzione

Il replay adatta il coupon MAIN-5V-IN3-NE-SHOULDER-MAC e riusa KiCad
nativo e la verifica Phoenix del selettore USB. Eseguire dal checkout
completo del feature con una destinazione inesistente. Per un checkout
sparso, `PHOENIX_MIGRATION_ROOT` può indicare la directory della
migrazione in un checkout completo con lo stesso checkpoint.

```sh
kicad_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-in3-east-shelf-mac
"$kicad_python" "$lot/replay.py" /tmp/phoenix-aon-east-shelf-replay
cmp "$lot/evidence.json" /tmp/phoenix-aon-east-shelf-replay/evidence.json
```

Il PCB risultante è in `refill-candidate/phy-joint.kicad_pcb` nella
destinazione. Due replay hanno prodotto lo stesso PCB byte per byte.
