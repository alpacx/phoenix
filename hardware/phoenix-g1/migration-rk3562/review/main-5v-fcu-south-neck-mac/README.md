# MAIN-5V-FCU-SOUTH-NECK-MAC

Su F.Cu la sezione centrale del tratto +5V_MAIN
`b66ceff2-200d-480a-a5cf-caa5652e38a7` passa da 0,20 a 0,36 mm per
0,510 mm, fra (51,47; 31,10) e (51,98; 31,10) mm. Le due estremità
da 0,20 mm conservano asse ed estremi originali. Il rame aggiunto
occupa x51,29–52,16 e y30,92–31,28 mm.

Dopo refill, salvataggio e reload coincidono le 121 firme DRC per tipo,
severità, UUID e XY. KiCad può scegliere punti diversi per visualizzare
le linee di collegamento aperte. L'audit raggruppa gli oggetti per
continuità fisica e verifica che coincidano tutte le 289 coppie di isole
aperte su 189 reti. Passano 917 verifiche del checkpoint e quattro del
selettore USB. Tutti e tre i segmenti appartengono al gruppo con TP3.1 e
C1203.1. Si conservano i 574 gruppi elettrici, i ritorni delle quattro
vie GND più vicine e i poligoni riempiti dei piani In1 e In4. Il confronto
del PCB ricaricato isola il delta ai tre segmenti. Zero chiusure
candidate e zero chiusure adottate.

Per il tratto intero da 0,950 mm, il modello a sezione rettangolare
con rame esterno da 35 µm e resistività a 20 °C stima 2,340 → 1,781 mΩ
(−23,9%). Corrente ammissibile, temperatura e caduta reale del ramo
richiedono una verifica fisica.

## Riproduzione

Padre Git `3a478199018243a902b5183ce732f5b20c614856`. Il replay adatta
[la prova della diagonale nord-est](https://github.com/alpacx/phoenix/commit/a8b810aa2224de489aed9b2691d6d1bd9aae54df)
e riusa l'audit USB esistente. KiCad 10.0.7 ARM64 esegue refill, DRC e
verifica di continuità. In PCB Editor si può riprodurre la segmentazione
con le coordinate sopra. Il replay fissa anche gli UUID e verifica il
risultato dopo reload. Due esecuzioni hanno prodotto PCB ed evidenza
identici.

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/main-5v-fcu-south-neck-mac
scratch=$(mktemp -d)
"$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
shasum -a 256 "$scratch/run/refill-candidate/phy-joint.kicad_pcb"
```
