# MEM-U2-N3-RAIL-MAC

Tre raccordi KiCad da 0,20 mm su F.Cu collegano U2.N3 a L403.2 sul
checkpoint LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Dal centro di N3 (27,200; 9,975 mm) raggiungono il segmento da 0,35 mm
`1b2f1596-cc97-4241-bc34-8b011ae4042d` presso (25,725; 9,450 mm).
Il segmento raggiunge L403.2 già sul padre. I coupon aggiungono soltanto
piste nel rettangolo x25,55–27,45 e y8,85–10,55 mm, senza nuovi fori.

| Posa | Lunghezza | Nuove firme DRC | Ostacoli rilevati | Campioni di mezzeria coperti da In1 |
|---|---:|---:|---|---:|
| Diretta | 1,566 mm | 5 | Tre corti GND, più distanza insufficiente da rame GND e foro A1_B | 158/158 |
| Sud | 2,003 mm | 5 | Tre corti e un incrocio con A1_B, più ponte di maschera presso N2 | 122/203 |
| Nord | 2,381 mm | 13 | Corti, incroci e clearance sui raccordi GND davanti al pad | 242/242 |

Il DRC dopo ricarica conserva tutte le 121 firme del padre per tipo,
severità, UUID e XY, anche dopo refill. Ogni coupon scende da 289 a 288
aperture, ma introduce corti. Tutte le pose sono respinte. Saldo idoneo
e adottato pari a zero.

Dopo ricarica e refill le 917 coppie pregresse e il collegamento
N3–L403.2 risultano presenti nel modello di connettività. La copia
combinata ripete questi controlli e verifica le quattro coppie del
selettore USB. Il confronto poligonale misura 0 mm² di massa aggiunta
o persa su In1/In4, anche rispetto al padre riempito nuovamente.
Il tratto aggiunto ha una resistenza geometrica stimata fra 3,86 e
5,86 mΩ con rame da 35 µm a 20 °C. Caduta sotto carico,
disaccoppiamento, timing DDR e prove elettriche restano aperti.

Una ripresa utile richiede assegnare la riposa dei raccordi GND
presso (26,725; 9,625) e (26,370; 9,855), oppure assegnare una
transizione multistrato con verifica del riferimento e del fanout A1_B.
Gli UUID e le coordinate di ogni interferenza sono in `evidence.json`.
Ore effettive non rilevate.

## Riproduzione

Dalla radice del feature branch con KiCad 10.0.7 ARM64 e il Python incluso.
Il replay deriva dal lotto Mac U2.K3 e riusa il DRC nativo, la verifica
USB in `verify_layout_delta.py` e l'inventario rame in
`make_join_checkpoint.py`. I PCB privati generati e i DRC nativi restano
nella directory di output.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/mem-u2-n3-rail-mac"
out=$(mktemp -d /tmp/phoenix-n3.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
cmp "$r/evidence.json" "$out/evidence.json"
```
