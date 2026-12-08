# MEM-U2-F5-RAIL-MAC

Su copia privata del checkpoint LCSC, tre pose F.Cu da 0,20 mm
uniscono U2.F5 all'estremo (29,120; 6,580) mm del raccordo
`67885452-f428-4583-8aaf-3f26cc643b37` sul rail +1V1_LPDDR4.
Il perimetro del rame aggiunto è x28,35–29,65 e y5,00–6,95 mm.
Il replay conserva piste e vie pregresse, land, passivi e piani.

| Posa | Lunghezza | Nuove firme DRC | Esito |
|---|---:|---:|---|
| Diretta | 1,199 mm | 4 | Corto a G5, incrocio del ritorno GND, clearance e ponte in maschera |
| Est | 1,328 mm | 9 | Due corti alle piste GND. Distanza dalla via GND 0,040 mm contro 0,200 mm richiesti |
| Ovest | 1,606 mm | 5 | Ponte in maschera a G5 e quattro violazioni di clearance |

A ovest il tratto verticale a x28,580 mm lascia 0,030 mm contro
0,0762 mm richiesti dal lancio DQ4_A
`b3cc0c4b-d712-460b-8729-b77915f1f058`. Il rientro verso il rail
lascia 0,0719 mm contro 0,1000 mm richiesti da G5. Il ritorno GND
`30df645b-a5ff-4384-ae65-138c35212367` lascia 0,070 mm contro
0,200 mm richiesti. Per riprendere questa geometria occorre concordare
un perimetro che consenta di riposare il lancio DQ4_A e il ritorno G5
mantenendo i loro estremi e verificando di nuovo DDR e riferimento.

Dopo il salvataggio e la ricarica, tutte le pose conservano le 121 firme
DRC pregresse per tipo, gravità, UUID e XY, le 917 coppie del checkpoint
e le quattro coppie del selettore USB nella copia combinata. U2.F5
raggiunge topologicamente L403.2 in ciascuna posa. Il marker F5–rail
scompare e le aperture grezze passano da 289 a 288. I poligoni GND
salvati su In1 e In4 mostrano 0 mm² persi o aggiunti. I corti e le
clearance sotto soglia rendono inutilizzabili le tre pose. Il bilancio
adottato è di zero chiusure, con 289 aperture. Caduta sotto carico,
integrità DDR e qualifica di fabbricazione restano aperte.

## Riproduzione

Dalla root del feature branch con KiCad 10.0.7. Il replay usa pcbnew
e gli strumenti Phoenix di inventario rame e verifica del selettore.
[evidence.json](evidence.json) contiene hash dei PCB ricaricati,
coordinate e UUID delle aggiunte e regressioni DRC per singolo oggetto.

```sh
p=hardware/phoenix-g1/migration-rk3562
out=$(mktemp -d)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$p/review/mem-u2-f5-rail-mac/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
```

Il secondo replay ha riprodotto evidence.json byte per byte. Tempo
trascorso osservato dall’ispezione del rame alla verifica del replay: 131 s.
