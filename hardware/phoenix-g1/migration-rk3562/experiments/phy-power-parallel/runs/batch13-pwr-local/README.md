# PMIC locale su batch13

C415.1 raggiunge U4.48 su PMIC_1V8D con 1,101 mm di pista da 0,20 mm su F.Cu. C415 passa dalla posizione di parcheggio a (64,74 mm, 6,26 mm). C415.2 riusa la via GND a (65,30 mm, 5,25 mm) e raggiunge la piazzola esposta U4.69. Il contatto conservativo fra pista e piazzola U4.48 misura 0,001948 mm². Il piano In1 copre l'intera nuova pista e il confronto poligonale rileva superfici GND identiche su In1 e In4. [Checkpoint](../../layout-batch13-pwr-local.json) · [Verifica](verification.json)

C424 si sposta di 0,564 mm per liberare il posto per C415. Il tratto di +3V3_SYS fra la fine del collo esistente di U4.45 e C424.1 passa da 4,760 a 4,593 quadrati geometrici. Il ramo di ritorno locale di C424.2 passa da 2,667 a 2,534 quadrati. I gruppi fisici di U4.45, C424 e della via di distribuzione a (66,10 mm, 8,10 mm) restano connessi. La risposta transitoria, il rumore e il margine del contatto di U4.48 richiedono prove elettriche e di fabbricazione.

Il PCB ricaricato scende da 295 a 294 unioni aperte. Conserva 121 firme DRC preesistenti, 2.008 istanze di piazzola, 138 gruppi già connessi e 911 coppie del checkpoint di partenza. Il selettore USB verifica 912 coppie di layout e quattro proprie. [DRC](drc.json) · [USB](usb.json)

## Altri raccordi studiati

- **PMIC_VREF e PMIC_1V8A.** Il tratto diagonale da 0,50 mm e l'uscita da 0,127 mm di +3V3_SYS occupano le vie di fuga di U4.46 e U4.44. Nel campionamento locale con gradino da 5 µm e contatto nominale minimo di 15 µm, nessuna uscita radiale da 0,20 mm mantiene 0,20 mm di distanza dalle altre reti. Fra il bordo del cortile di U4 e L403 ci sono 0,950 mm contro i 1,010 mm del cortile dei condensatori C413 e C414 orientati verticalmente. Le pose frontali provate per C414 sono respinte per sovrapposizione dei cortili e violazioni su rame. [Contatti prima](parent-toe-screen.json) · [Contatti dopo](route-toe-screen.json) · [Ricerca](analog-and-sd-grid.jsonl)
- **DDR_FB, +1V1_LPDDR4 e PMIC_VDC.** La via da 0,45/0,20 mm a (60,35 mm, 13,25 mm) del coupon storico DDR_FB cade nel ramo VCCIO_ACODEC e dista 0,158 mm dal centro della sua via corrente. Il contatto radiale da 0,20 mm di U4.27 è bloccato dal ramo frontale VCCIO_ACODEC. U4.26 dispone di contatti radiali da 0,20 mm, ma i siti locali attorno a (60,00 mm, 13,25–13,50 mm) interferiscono anche con +3V3_IO su In2. U4.61 incontra +1V8_SYS a nord. [Contatti](parent-toe-screen.json)
- **Commutazione e rail.** Il router frontale prova PMIC_SW1–4, DDR_FB e i tre rami COM. Gli esiti non chiudono unioni con piste da 0,20 o 0,35 mm. Anche il campionamento dei contatti di SW1–4 resta chiuso: il rame adiacente di +3V3_SYS e GND limita le uscite per gli induttori. Lo studio dei rail VDD_GPU, VDD_LOGIC e +3V3_PMU da 0,35 mm, sui quattro strati instradabili e con margini di 3 e 6 mm, non trova unioni adottabili. [Griglia 0,20 mm](switch-front-200um.jsonl) · [Griglia 0,35 mm](switch-front-350um.jsonl) · [Rail](power-rail-grid.jsonl)
- **+3V3_IO.** I gruppi aperti vicino a (46,52 mm, 22,00 mm) e (46,85 mm, 22,40 mm) appartengono al perimetro U1. Rimangono per una verifica dedicata.

## Riproduzione

Dalla directory `hardware/phoenix-g1`, con il Python di KiCad:

```sh
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
EXP=migration-rk3562/experiments
LAYOUT="$EXP/phy-power-parallel"
RUN="$LAYOUT/runs/batch13-pwr-local"
"$PY" tools/route_batch13_pmic_1v8d.py
"$PY" "$EXP/usb-current-selector/verify_layout_delta.py" "$LAYOUT/layout-batch13-pwr-local.json" --output "$RUN/usb.json"
"$PY" tools/screen_batch13_pmic_toes.py "$LAYOUT/runs/batch13/phy-joint.kicad_pcb" "$RUN/parent-toe-screen.json"
"$PY" tools/screen_batch13_pmic_toes.py "$RUN/phy-joint.kicad_pcb" "$RUN/route-toe-screen.json"
```

KiCad assegna nuovi UUID alle piste generate a ogni esecuzione. La geometria e i controlli vengono riprodotti e i rapporti riportano l'hash della copia effettivamente verificata.
