# AON-3V3-FCU-INNER-RISE-MAC

Sul checkpoint LCSC 8718a38e, il segmento F.Cu +3V3_AON
`7e824d64-a3de-43a5-bb11-71020ac8e0ea` va da (13,00; 16,75)
a (13,00; 15,75) mm. Tre segmenti coassiali da 0,25 mm conservano
il profilo di rame originale. Due raccordi da 0,20 mm collegano
il rinforzo da 0,32 mm, centrato a x13,06 mm fra y16,02 e 16,28 mm.
La larghezza dell'unione sale a 0,345 mm sui 0,26 mm centrali.
Il rame aggiunto ricade interamente nella finestra prenotata.

La prima riposa tagliava il rame originale e peggiorava la stima
resistiva. La prima aggiunta sovrapposta generava un marker
`track_dangling`. Il candidato usa innesti espliciti ai due estremi
e mantiene il percorso originale. Con rame esterno da 35 µm a 20 °C,
il modello geometrico del tratto stima 1,970 → 1,829 mΩ, circa −7,2%.
La stima trascura il contributo dei raccordi e delle estremità
arrotondate del rinforzo. La verifica elettrica è CAD.

Dopo refill e ricarica, due replay producono PCB ed evidenza identici.
Il DRC conserva 121 firme per tipo, severità, UUID e coordinate.
Restano 289 aperture fra le stesse isole su 189 reti. La connettività
conserva 574 gruppi e verifica i nuovi raccordi, le 917 coppie del
checkpoint e le 4 del selettore USB. I piani coincidono byte per byte.
I quattro ritorni GND vicini conservano la continuità e i 2.121 punti
campionati trovano massa su ciascuno degli strati In1 e In4.
Chiusure sul candidato e adottate pari a zero.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 su macOS:

```sh
k=/Applications/KiCad/KiCad.app/Contents
lot=hardware/phoenix-g1/migration-rk3562/review/aon-3v3-fcu-inner-rise-mac
scratch=$(mktemp -d)
PATH="$k/MacOS:$PATH" "$k/Frameworks/Python.framework/Versions/3.9/bin/python3" -B \
  "$lot/replay.py" "$scratch/run"
cmp "$lot/evidence.json" "$scratch/run/evidence.json"
```

Il replay adatta il precedente northwest escape (`4eb2e50d`) e usa le
API native KiCad e le verifiche di continuità Phoenix, incluso il
selettore USB. In un worktree sparso, `PHOENIX_CAD_LAYOUT` può puntare
alla directory `experiments/phy-power-parallel` di un checkout completo
con il checkpoint indicato. Il PCB candidato è in
`$scratch/run/refill-candidate/phy-joint.kicad_pcb`.
