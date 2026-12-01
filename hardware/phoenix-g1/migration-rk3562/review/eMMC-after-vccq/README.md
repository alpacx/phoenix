# eMMC dopo il raccordo VCCQ

Il checkpoint verificato è `layout-peripheral-rxd0-emmc-vccq.json`,
SHA-256 `8eff00ccce542974621ba75257bfd8d7f493dd4e9acce836eb95d0ad05a97897`.
Il PCB ricaricato conserva 290 unioni aperte su 190 reti, 121 firme
DRC, 916 coppie del layout e quattro del selettore USB. Nessuna
geometria di questo studio viene adottata.

- **CMD.** Liberando la via, il raccordo di K5 e il tratto In3 di
  RESET_N, M5 raggiunge R8002.2 con 11,056 mm di rame e due vie.
  La copia ricaricata chiude CMD ma apre la coppia
  R8003.2–U8001.K5 e aggiunge una firma `track_dangling`.
  La proiezione non rileva nuove perdite di riferimento sopra 1 µm²
  sul rame esistente. RESET_N non si ripristina nelle prove
  che rilasciano anche J5, K8 o entrambi, con guardie da 0,35,
  0,50 e 0,65 mm. Le otto prove con posizione della via vincolata
  e ordine dei segnali variato raggiungono il primo terminale
  ma lasciano aperto il secondo.
- **VCCQ C6.** D6 non è presente nel land pattern. Liberando il ramo
  adiacente E6 da 3,3 V, C6 raggiunge R8006.2 con 8,650 mm di
  rame e due vie. Il ramo da 3,3 V non si ripristina mantenendo
  fermo il raccordo GND di E7, anche nel tentativo con pista da
  0,20 mm. Rilasciando anche quel raccordo, la ricostruzione E6/F5
  raggiunge il banco da 3,3 V con 3,072 mm da 0,25 mm e una via.
  Il nuovo lancio lascia E7 senza siti per via o raccordi verso i
  quattro punti GND provati sul retro. Nemmeno l'ordine inverso,
  con E7 ricostruito per primo verso quattro vie esistenti,
  ripristina entrambe le funzioni.
  Sul PCB ricaricato della prova C6 con il ramo da 3,3 V ripreso
  restano interrotte tre coppie GND preesistenti, fra cui il
  ritorno di U1.A1. Appaiono una firma `track_dangling` e
  116 campioni con perdita di riferimento sul VCCQ esistente.
- **VDDI e masse isolate.** C2, C4, N2 e N5 hanno ciascuno quattro
  land fisici da 0,25 mm a passo 0,50 mm. Con distanza da 0,20 mm
  il varco diagonale consente al massimo 0,12855 mm di larghezza,
  inferiore ai 0,20 mm richiesti. Il centro della pista rimane
  entro 0,11771 mm dalla sfera, prima di considerare altro rame.
  La distanza cercata per il centro di una via ordinaria
  fuori dal land è almeno 0,40 mm.
- **CLK.** R8004.2 si trova a (47,99; 19,00) mm, entro la proiezione
  del courtyard U1. Una chiusura fino a quella piazzola richiede
  il coordinamento con l'area riservata al SoC.

Il confronto nativo usa i file di progetto e le regole del checkpoint,
ricostruisce i piani e ricarica il PCB. Le prove sono circoscritte alla
geometria eMMC e agli endpoint indicati. La qualifica elettrica e di
fabbricazione resta aperta.

Per riprodurre le prove principali dalla root che contiene il checkpoint
e i rapporti precedenti, con Python di KiCad 10:

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
layout=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
review=hardware/phoenix-g1/migration-rk3562/review/eMMC-after-vccq
checkpoint="$layout/layout-peripheral-rxd0-emmc-vccq.json"
"$KICAD_PY" "$review/reproduce.py" "$checkpoint" "$review/joint-results.json"
"$KICAD_PY" "$review/package_limits.py" "$layout/runs/peripheral-rxd0-emmc-vccq/phy-joint.kicad_pcb" "$review/package-limits.json"
"$KICAD_PY" "$review/../storage-radio-io-rxd2/verify_parent.py" "$checkpoint" "$review/verification.json"
```
