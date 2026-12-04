# Copertura reale dello STEP LCSC

**Il file STEP contiene il corpo PCB e 27 istanze di componenti su 378 footprint.** KiCad 10.0.7 risolve tutte le 27 dichiarazioni, cinque famiglie di passivi. Entrano 4/190 footprint top e 23/188 bottom. Gli altri 351 footprint sono privi di dichiarazione 3D nel PCB. L'opzione `--subst-models` produce le stesse occorrenze. L'export `--board-only` contiene un solo solido, senza componenti. [Inventario per riferimento](model-coverage.tsv) · [Esiti, modelli e hash](verification.json)

La verifica legge le relazioni di assieme AP214 nel file STEP. Le 27 occorrenze sono collegate al prodotto radice con i rispettivi reference designator. I sei solidi del file completo sono cinque definizioni di modello riutilizzate e il corpo scheda. Sul file con il solo corpo, i vertici misurati occupano x 0–90, y −40–0 e z 0–1,510 mm. Il PCB è nominalmente **90 × 40 × 1,600 mm**. Il corpo esportato in questo profilo misura **1,510 mm in Z**, quindi ai fini di una sezione meccanica va distinta la quota STEP dallo spessore PCB nominale.

| Gruppo verificato | Istanze effettive | Volumi esclusi dal STEP corrente |
| --- | ---: | --- |
| Case, 7 riferimenti | 0/7 | J1 USB-C, J2 RJ45, J2001 U.FL, U25 Wi-Fi. H8103–H8105 sono fori nel corpo PCB e non includono viteria. |
| Figlia, 7 riferimenti | 0/7 | J3 DF40, U4, U26, C434 e C445. H8101/H8102 sono fori nel PCB e non includono distanziali. |
| Dissipatore, 16 riferimenti | 10/16 | Sono inclusi C511, C515 e C2301–C2308. Mancano U1, U2, U4, U5, U8001 e L501. |

## Risorse locali

- **279 footprint senza modello associato** hanno un template locale omonimo con solido disponibile e impronta coincidente per numero e geometria dei pad, lato/posa locale, contorni Fab e courtyard. Sono 272 passivi standard e sette riferimenti basati su librerie importate. Il report identifica il file solido e il suo hash, anche quando il template punta a VRML e il solido STEP è il file omonimo. Sono corrispondenze del package CAD. L'altezza del componente acquistato e le tolleranze del fornitore richiedono riscontro separato. Per le regioni critiche sono candidati locali C434 e C445, assenti dall'export corrente.
- **J2001** ha uno STEP locale con lo stesso codice base Hirose `U.FL-R-SMT-1`. Il pin 1 del template è a (−1,525; 0), quello del PCB a (0; 1,525) mm rispetto all'origine. La numerazione delle masse e le forme dei pad differiscono. È un modello candidato a registrazione, senza equivalenza diretta di template.
- **J3** ha nella libreria KiCad il footprint del plug `DF40C-40DP-0.4V`. Il modello dichiarato nella libreria `Connector_Hirose_DF40.3dshapes` è assente dall'installazione locale. Il template cade sullo stesso centro del pin 1, con differenze nell'insieme dei pad. La controparte `DF40HC(3.5)-40DS` è il socket della figlia, con un volume distinto dal plug sulla base.
- **J2** ha un rimando VRML storico per `HR911130A` in librerie del progetto. La ricerca locale dei file non ha trovato quel VRML o uno STEP omonimo. Per **J1, U1 e U2** la ricerca nei file locali non ha trovato un solido con corrispondenza esatta alla parte. Il precedente [studio meccanico](../mechanical-batch13-pwr-local.md) fornisce quote in pianta e dimensioni nominali, da usare come riferimento documentale.

La copertura risultante è insufficiente per valutare interferenze del case, accoppiamento della figlia, pressione del TIM o raffreddamento. Restano da rappresentare l'assieme e gli organi di fissaggio, i connettori innestati e i volumi di dissipatore e figlia.

## Riproduzione

Dalla radice del worktree, KiCad 10.0.7 macOS. Il programma usa le librerie già installate, verifica il PCB LCSC per SHA-256 e genera tre STEP in sequenza in una directory temporanea. Inventario e report sono riproducibili byte per byte. L'hash geometrico copre topologia e assieme prima del blocco di presentazione. Il file STEP nativo può variare nell'header e nell'ordine degli stili colore.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/mech-step-lcsc
scratch=$(mktemp -d)
"$p" -B "$r/coverage.py" "$scratch"
cmp "$scratch/model-coverage.tsv" "$r/model-coverage.tsv"
cmp "$scratch/verification.json" "$r/verification.json"
```
