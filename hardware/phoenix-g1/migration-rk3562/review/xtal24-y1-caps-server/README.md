# XTAL24-Y1-CAPS-SERVER

**Sospeso per margine elettrico.** Le due varianti private chiudono Y1.1–C1501.1 e Y1.3–C1502.1, ripristinano entrambi i ritorni e riducono le aperture da 287 a 285 su 189 reti. Chiusure adottabili 0, adottate 0, miglioramenti senza chiusure 0. Il risultato è un coupon riproducibile con due chiusure CAD sperimentali e quattro aperture dell'oscillatore ancora aperte.

## Padre e prenotazione

Il registro nel worktree operativo e il riferimento locale `origin/hardware` coincidono a `adf1741e7e5f88fc071a184647fd74d832a6459a`. La riga in lavorazione e il lock indicano entrambi `phoenix-server`, questo worktree e la base `73d0689a03c6509326e3ea409880ceca221a64c3`. La prenotazione aggiunge soltanto l'aggiornamento della riga del registro sopra quella base. La delega IO di codex-root copre la sola copia privata e i due condensatori con i loro rami e ritorni. I corridoi riservati al Mac restano fuori dal delta.

Padre adottato C1612 + R1503. SHA-256 manifest `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. SHA-256 PCB `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`, verificato anche dal blob Git. Le aperture censite dal DRC partono da Y1.1 (33,40; 32,60) e Y1.3 (35,60; 30,90) mm. Y1, U1, R1501/R1502 e il fanout preesistente sono fissi. [Registro](../../BACKLOG.md) · [Manifest](../../experiments/phy-power-parallel/layout-c1612-r1503.json)

## Pose, piste e ritorni

La ricerca a quattro orientamenti usa griglia da 0,10 mm, con verifica delle forme rame native di KiCad e una distanza minima nello screening di 0,210 mm da rame estraneo per le piste da 0,20 mm. La prima ricerca richiede l'intero courtyard in finestra. Per C1502 dà zero sedi, con il lato est occupato da Y2002 e il lato nord stretto fra l'ingombro di Y1 e y29. La seconda ricerca usa il confine della prenotazione per l'ingombro fisico e il rame, conserva il controllo di collisione su tutto il courtyard e aggiunge quattro ordinate presso la stretta fascia nord. Il miglior C1502 ha ingombro fisico a partire da y29,005 mm. Il suo courtyard si estende fino a y28,985 mm e resta a 0,010 mm dal courtyard di Y1. Questa separazione nominale CAD richiede una verifica delle tolleranze di montaggio.

La seconda ricerca dà 6.923 combinazioni compatibili di posizioni e punti di ritorno alla massa esistente. Nessun asse rettilineo esaminato raggiunge direttamente il centro del pad GND sullo stesso lato di Y1 rispettando gli ostacoli e i limiti impostati. Lo screening non esaurisce tutte le geometrie possibili. [Geometrie e conteggi](screen.json)

| Variante | Corpo C1501 e posa | Segnale / GND (mm) | Corpo C1502 e posa | Segnale / GND (mm) |
| --- | --- | ---: | --- | ---: |
| Principale | (33,40; 34,10), 0° | 1,575 / 0,849 | (34,90; 29,49), 180° | 1,427 / 0,051 |
| Alternativa | (33,50; 34,10), 0° | 1,547 / 1,082 | (34,90; 29,49), 180° | 1,427 / 0,051 |

La variante alternativa sposta C1501 e cambia il punto di innesto del suo ritorno da (33,40; 34,80) a (35,02; 34,40) mm. C1502.2 si innesta in entrambe a (34,37; 29,50) mm. Sono rimosse solo le code GND dedicate nelle sedi di partenza e la via dedicata di C1501. Non ci sono nuove vie. Nel primo replay la rimozione parziale del vecchio ramo di C1502 lasciava il segmento `92731b14-8d83-4f63-9f5c-a90a22983a35` pendente. La rimozione del ramo dedicato fino alla sua via fissa elimina la violazione e preserva tutti i gruppi di pad preesistenti.

## Verifiche e decisione

Su KiCad 10.0.7 ARM64, refill e DRC dopo reload conservano tutte le 121 firme di violazione per tipo, severità, UUID e XY, anche con il selettore USB. Il saldo per rete perde una sola apertura su XIN24M e una sola su XTAL24_DRIVE. Il JSON conserva anche il delta delle coppie rappresentative del ratsnest. KiCad può scegliere estremi diversi fra oggetti già equipotenziali, perciò l'audit verifica separatamente che ogni gruppo di pad del padre resti connesso. Passano 917 coppie pregresse, quattro verifiche C1612/R1503, quattro locali e quattro USB nel combinato. In1 e In4 GND sono geometricamente identici al padre dopo refill. In1 copre il 100% in proiezione delle quattro nuove piste di ciascuna variante. [Verifica differenziale](verification.json)

Le piste di segnale aggiungono stime di 0,261 e 0,237 pF sul 3313 oppure 0,178 e 0,161 pF sul 7628. Nel modello XTAL24-LOAD-BUDGET, con il percorso via R1502.2 e il resto del fanout rappresentato dalle lunghezze di riferimento, la variante principale stima 13,55 / 12,90 pF a condensatori al massimo di tolleranza e 1 pF/pin rispettivamente per 3313 / 7628. Anche a 0 pF/pin si stimano 13,05 / 12,40 pF contro il tetto di screening di 12 pF. L'alternativa cambia il risultato di circa 0,001 pF. Il calcolo è una proiezione del loop completo, che resta aperto. L'estrazione sul loop finale, il valore di carico da concordare, la frequenza e il margine di avvio ai corner restano da determinare. La prenotazione consente la riposa dei condensatori esistenti. Il minimo esperimento elettrico successivo richiede una nuova autorizzazione per ricalcolare entrambi i valori e provarli nella posa compatta su un loop rappresentativo. [Modello storico nel commit d48eb24](https://github.com/alpacx/phoenix/blob/d48eb243567d6cd57c137ab2c7fcc6461bce0b7f/hardware/phoenix-g1/migration-rk3562/review/xtal24-load-budget/README.md)

Lo screening delle due finestre dura 4,6 s. Refill e reload richiedono circa 7,3 s per variante, altrettanto per ciascuna delle due copie USB. I quattro replay più il refill del padre richiedono circa 33 s di CLI CAD. L'audit delle continuità, dei poligoni e delle firme richiede circa 19 s. Chiusure ammissibili per lotto 0.

## Riproduzione

Preparare una directory privata con `coupon.py` e `verify_coupon.py`. I file KiCad del checkpoint si recuperano con `git show adf1741:<percorso>` o estraendo dal commit con `git archive`. Conservare la gerarchia di `hardware/phoenix-g1` per script USB, `tools/drc_regression.py` e librerie di footprint. Per gli ingressi nella radice privata:

- Da `experiments/phy-power-parallel` copiare `layout-c1612-r1503.json` come `manifest.json`. Da `runs/c1612-r1503` copiare `phy-joint.kicad_pcb`, `phy-joint.kicad_pro`, `phy-joint.kicad_dru`, `fp-lib-table`, `drc.json` come `adopted-drc.json` e `verification.json` come `adopted-verification.json`.
- Nella copia privata di `fp-lib-table`, risolvere `${KIPRJMOD}` al percorso privato della directory originale `runs/c1612-r1503` e rendere disponibili le librerie versionate. La variabile `KICAD10_FOOTPRINT_DIR` deve puntare alle librerie standard di KiCad 10.
- Copiare il PCB in `runs/pmic-image-ldo-c468` come `usb-common.kicad_pcb` e il PCB in `experiments/usb-current-selector` come `usb-selector.kicad_pcb`.

Dalla radice privata, con Python di KiCad e la sua CLI:

```sh
for area in baseline candidate alternate usb baseline-usb; do
  mkdir -p "$area"
  cp phy-joint.kicad_pro phy-joint.kicad_dru fp-lib-table "$area/"
done
cp phy-joint.kicad_pcb baseline/
python3 coupon.py
python3 coupon.py rame_GND+rame_GND 0 candidate/phy-joint.kicad_pcb
python3 coupon.py rame_GND+rame_GND 1 alternate/phy-joint.kicad_pcb
for area in baseline candidate alternate; do
  kicad-cli pcb drc --refill-zones --save-board --format json \
    -o "$area/refill.json" "$area/phy-joint.kicad_pcb"
  kicad-cli pcb drc --format json -o "$area/drc.json" "$area/phy-joint.kicad_pcb"
done
python3 verify_coupon.py --combine
for area in usb baseline-usb; do
  kicad-cli pcb drc --refill-zones --save-board --format json \
    -o "$area/refill.json" "$area/phy-joint.kicad_pcb"
  kicad-cli pcb drc --format json -o "$area/drc.json" "$area/phy-joint.kicad_pcb"
done
python3 verify_coupon.py
```
