# MEM-U2-SOUTH-RAIL-MAC

Tre raccordi reali su F.Cu, larghi 0,200 mm, collegano l’isola U2.W5/W8 al ramo
alimentato da L403.2 nella copia del checkpoint LCSC `8718a38e…`. Tutti e
tre sono respinti dal DRC. Sul checkpoint adottato restano 289 aperture.

Il perimetro riservato è x30,5–31,7 mm e y13,5–15,7 mm su F.Cu. Gli attacchi
sono gli estremi a (31,065; 13,895) e (31,025; 15,125) mm dei segmenti
`2bde417a-4b15-4131-a1e1-f0cb57439dd4` e
`3aed9a38-95f9-403b-be39-33a601c39976`.

| Posa | Lunghezza | Nuove firme DRC | Esito |
|---|---:|---:|---|
| Diretta | 1,231 mm | 3 | Corto a U2.Y8, incrocio della pista GND e ponte in maschera |
| Est | 1,638 mm | 5 | Corti a DQ14_B e DQ15_B, clearance da Y8 di 0,095 mm e dal foro DQ14_B di 0,2087 mm |
| Ovest | 1,578 mm | 2 | Corto e incrocio della pista GND di U2.Y8 |

Al taglio y14,525 mm il centro della nuova pista deve restare tra x30,600 e
31,600 mm. Il segmento GND `60a485c6` attraversa il lato ovest del taglio,
da x30,175 a 31,100 mm, e il pad GND Y8 a x31,200 mm occupa il varco
successivo. Al lato est, i fori di DQ14_B e DQ15_B sono centrati a x31,600 mm
e distano 0,325 mm dal taglio. Con foro da 0,200 mm, clearance foro di
0,250 mm e semilarghezza pista di 0,100 mm, il centro della nuova pista
deve stare ad almeno 0,450 mm dal centro del foro. I fori escludono quindi
il corridoio da x31,289 a 31,600 mm sul taglio. Questo intervallo si
sovrappone al rame GND già tenendo conto della sola semilarghezza della
pista. Con rame e fori fissi, il taglio blocca un raccordo F.Cu nel
perimetro registrato. Una ripresa richiede l’autorizzazione a riposare il
ritorno di Y8 o a cambiare strato con verifica del riferimento DDR.

Sul PCB ricaricato, ogni posa conserva le 121 firme DRC pregresse per
tipo, severità, UUID e coordinate, tutte le 917 coppie storiche e le
quattro verifiche USB nella copia combinata. U2.W5 e U2.W8 raggiungono
L403.2 e il marcatore bersaglio scompare (289→288 grezze). Il confronto
dei poligoni salvati di GND su In1 e In4 dà zero area persa o aggiunta.
La sezione del nuovo rame rispetta il minimo nominale di 0,200 mm. Il
modello resistivo del solo raccordo dà 3,03–4,03 mΩ a 20 °C assumendo
35 µm di rame. La stima esclude package, vie, sorgente e transitori.
I corti rendono tutte le pose elettricamente inaccettabili. Saldo adottato
0, 289 aperture sul checkpoint.

## Riproduzione

Dalla radice del feature branch, con KiCad 10.0.7 ARM64 e il Python incluso.
Lo script adatta il precedente lotto Mac F5 e riusa i controlli Phoenix
`verify_layout_delta.py` e `make_join_checkpoint.py`. Le copie complete,
con UUID deterministici, vengono generate nella directory temporanea.
Il replay produce lo stesso JSON, compresi gli SHA-256 dei tre PCB.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/mem-u2-south-rail-mac"
out=$(mktemp -d /tmp/phoenix-u2-south.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
cmp "$r/evidence.json" "$out/evidence.json"
```

[Dettagli DRC, continuità, rame e hash](evidence.json)
