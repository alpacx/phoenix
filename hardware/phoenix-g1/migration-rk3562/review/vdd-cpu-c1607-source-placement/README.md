# VDD-CPU-C1607-SOURCE-PLACEMENT

**Sospeso.** Saldo 287 → 287 aperture su 189 reti. Chiusure adottabili 0, adottate 0, miglioramenti senza chiusure 0.

## Padre e mandato

Il registro operativo e il riferimento locale `origin/hardware` coincidono al commit `71e75f29c3b4ff3fbcc474080ed3d0c1ea8f88ab` e pubblicano il lotto «In lavorazione». I lock del lotto e di `zona-C1607-source-placement` indicano entrambi `phoenix-server`, questo worktree e la base `e64456c58265d0d355610fabc98c6df7aa93c653`. Fra la base riportata dai lock e il riferimento del registro cambia soltanto BACKLOG. Padre fisico C1612 + R1503, SHA-256 PCB `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il corridoio I2C0 del Mac è distinto. Le prove sono eseguite su copie private.

## Risultato dello screening

Il DRC del padre espone C1607.1 verso il gruppo sorgente e verso C1605.1 e C1606.1. La prenotazione consente la sola posa di C1607 e dei suoi raccordi dedicati su B.Cu. C1607.1 parte da (44,20; 32,00) mm. C1607.2 mantiene il proprio raccordo B.Cu da (42,30; 32,00) a (41,40; 32,00) mm e la via GND esistente. L1001.2 a (61,00; 14,97) mm raggiunge la via sorgente fissata a (56,50; 28,50) mm. L'isola sorgente raggiunge zero delle sei sfere VDD_CPU di U1. Un raccordo alla sola via darebbe continuità lato regolatore, con la distribuzione verso il carico ancora aperta.

- **Finestra presso la via.** 29.768 pose su griglia di 0,05 mm, otto orientamenti distanziati di 45°, centro in x54,50–57,50 e y27,00–30,00 mm. Zero courtyard liberi. C2003 occupa la via in proiezione e blocca 29.646 pose. Il suo ingombro rilevato da KiCad cade in x55,475–57,525 e y26,755–30,245 mm.
- **Bordo ovest.** A 90° e 270°, il centro x54,50 mm evita C2003 per 61 ordinate per orientamento. C2004 blocca tutte queste pose, con sovrapposizioni aggiuntive verso U25 e C2006. La ricerca riguarda la griglia, gli angoli e gli oggetti fissi descritti. La sede precedente resta disponibile con il suo GND, mentre il corridoio sud precedente rimane escluso.
- **Sede riprogettabile.** L'esempio a (55,65; 28,20) mm, 90°, ha come sola collisione di courtyard C2003. Servirebbe una deroga al suo lock e la verifica dei raccordi PHY anche solo per provare questa ipotesi. La posa lascerebbe aperta la distribuzione verso U1. Il cambio di piazzamento da sottoporre a una nuova prenotazione è una sola sede B.Cu per C1607 presso l'uscita VDD_CPU di U1, insieme al raccordo di alimentazione verso quel gruppo e al ritorno locale. Il saldo deve includere le aperture del banco e ogni connessione persa. La finestra e la sezione vanno fissate sulla geometria di quel raccordo e sulla corrente prevista prima della prova.

Il collo è meccanico prima del calcolo della larghezza di un raccordo. Non esiste un candidato per misurare sezione, loop o induttanza. Il ramo preesistente alla via sorgente comprende piste da 0,20 mm e una via da 0,45/0,20 mm. La continuità lato regolatore da sola lascia aperta la verifica di corrente e disaccoppiamento a U1.

## Verifiche e riproduzione

KiCad 10.0.7 ARM64. Lo screening è in [screen.json](screen.json). Il [replay del padre](parent-verification.json) confronta con il DRC storico tutte le 121 firme di violazione per tipo, severità, UUID e XY, senza aggiunte o perdite. Il refill del padre ricaricato è byte-identico, conserva i piani GND In1/In4 e le partizioni di +5V_MAIN, +3V3_PHY, +3V58_WIFI e GND. Passano 917 coppie pregresse e quattro coppie del checkpoint adottato. Nella copia separata con il selettore passano anche le quattro coppie USB. Le coppie di oggetti rappresentative delle aperture possono cambiare fra esecuzioni DRC perfino a PCB byte-identico. Il replay registra il delta UUID/XY di queste coppie e controlla i conteggi per rete sul padre ricaricato. Lo screening in memoria dura circa 2,3 s e la sequenza CAD di DRC, refill e USB circa 29 s.

Per riprodurre usare una directory privata con `screen.py`, `audit.py` e la gerarchia `hardware/phoenix-g1` conservata. Recuperare con `git show 71e75f29:<percorso>` o `git archive 71e75f29` i file trascurati dal checkout.

1. Da `migration-rk3562/experiments/phy-power-parallel` copiare `layout-c1612-r1503.json` come `manifest.json`. Da `runs/c1612-r1503` copiare PCB, progetto, regole e `fp-lib-table`, più `drc.json` come `adopted-drc.json` e `verification.json` come `adopted-verification.json`. Nella tabella privata risolvere `${KIPRJMOD}` al percorso privato della directory originale `runs/c1612-r1503`, mantenendo le librerie `.pretty` ai percorsi versionati e le directory intermedie. Conservare il progetto e le regole del padre anche accanto alle copie `refill/phy-joint.kicad_pcb` e `usb/phy-joint.kicad_pcb`.
2. Copiare il PCB in `runs/pmic-image-ldo-c468` come `usb-common.kicad_pcb` e quello in `experiments/usb-current-selector` come `usb-selector.kicad_pcb`. Tenere gli script USB al loro percorso versionato e `drc_regression.py` in `hardware/phoenix-g1/tools`.
3. Dalla copia privata, con il Python di KiCad e la sua CLI, eseguire:

```sh
python3 screen.py phy-joint.kicad_pcb > screen.json
kicad-cli pcb drc --format json -o parent-drc.json phy-joint.kicad_pcb
kicad-cli pcb drc --refill-zones --save-board --format json -o refill/fill-drc.json refill/phy-joint.kicad_pcb
kicad-cli pcb drc --format json -o refill/drc.json refill/phy-joint.kicad_pcb
python3 audit.py --combine
kicad-cli pcb drc --refill-zones --save-board --format json -o usb/fill-drc.json usb/phy-joint.kicad_pcb
kicad-cli pcb drc --format json -o usb/drc.json usb/phy-joint.kicad_pcb
python3 audit.py > parent-verification.json
```
