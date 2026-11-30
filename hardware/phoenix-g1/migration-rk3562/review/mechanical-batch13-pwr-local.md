# Revisione meccanica del PCB RK3562

Il PCB misura **90 × 40 × 1,60 mm** nominali e contiene cinque fori M2. Il connettore RJ45 occupa 13,50 mm sopra il PCB e impedisce di estendere la figlia sopra quel volume con il DF40 da 3,50 mm. Display, comando, dissipatore e antenna interna richiedono ancora integrazione meccanica. L'ingombro del prodotto chiuso rimane da determinare.

Fonte CAD [checkpoint batch13-pwr-local](../experiments/phy-power-parallel/layout-batch13-pwr-local.json), SHA-256 `750e92678362151ab986f7998f6e4f35aeaacca0d2d714ff8fcd9d0afc1aaf37`. Quote in mm nel sistema del PCB, con origine nell'angolo superiore sinistro, X verso destra e Y verso il basso guardando il fronte. Il 90 × 40 deriva dalle mezzerie dei quattro segmenti Edge.Cuts. Un involucro esterno da 85 × 35 o 80 × 30 richiede una revisione del PCB.

## Connettori e scheda figlia

| Rif. | Ancoraggio XY e lato | Limiti del courtyard XY, min → max | Implicazione per l'involucro |
| --- | --- | --- | --- |
| J1 Molex 2012670005 | (7,130; 20,000) F, −90° | (−0,415; 14,455) → (8,675; 25,545) | USB-C sul lato sinistro. Il disegno indica 0,18 mm di sporgenza nominale del profilo oltre il bordo PCB, larghezza 9,39 ± 0,15 e altezza 3,71 ± 0,15. |
| J2 HanRun HR911130A | (76,700; 20,000) F, −90° | (68,195; 10,605) → (89,705; 29,395) | RJ45 sul lato destro. Corpo nominale 21,30 × 16,04 × 13,50. La linea frontale in serigrafia è a X 89,59, circa 0,41 mm dal bordo PCB. Il CAD usa serigrafia e courtyard per questo ingombro. |
| J3 Hirose DF40C-40DP-0.4V(51) | (67,500; 2,500) F, 0° | (62,405; 0,505) → (72,595; 4,495) | 40 pin, passo 0,40, corpo base 9,52 × 2,97. La controparte DF40HC(3.5)-40DS-0.4V(51) dà una distanza nominale di 3,50 fra le facce accoppiate dei PCB. |
| J2001 Hirose U.FL-R-SMT-1 | (53,000; 17,500) F, 0° | (50,955; 15,405) → (55,045; 19,595) | Per la configurazione con coassiale riservare il volume del plug, lo spazio per innesto/smontaggio e il raggio minimo del cavo scelto. |

Il RJ45 supera di **10,00 mm** il piano inferiore nominale della figlia. Usare il suo courtyard come limite preliminare in pianta e aggiungere margini per inserzione del cavo e tolleranze. Tra il courtyard di J3 e quello di J2 c'è una fascia libera di 6,110 mm in Y, misurata esclusivamente fra quei due connettori. La distanza fra H8101 e H8102 è 30,017 mm e le due posizioni rispetto a J3 sono (−14,50; +1,50) e (+15,50; +0,50). In pianta il socket della figlia può rientrare in questa zona, ma la sua sagoma, i componenti rivolti verso la base, il gioco verticale verso i componenti sotto la figlia e la chiave di orientamento richiedono un modello dell'assieme. Per i distanziali vanno confrontati altezza e tolleranza con la corsa di accoppiamento consentita dal DF40. Verificare entrambi i versi di montaggio e che una rotazione errata sia impedita prima che i contatti si tocchino. [Disegno Molex rev. C, fogli 1–2](../../reference/usb-C565324-sales-drawing-mirror.pdf) · [Disegno HanRun rev. A, pag. 2](../../reference/HR911130A.pdf) · [Studio DF40 e catalogo Hirose](../experiments/stacked-expansion/README.md)

Con i connettori su estremità opposte, un involucro deve essere aperto, separabile o montabile con una sequenza compatibile con entrambe le sporgenze. Registrare le aperture alla posizione delle bocche reali. Provare USB-C e RJ45 con i plug e i sovrastampaggi scelti, compresi accesso alla linguetta Ethernet, corsa di inserzione, flessione dei cavi e terminali/saldature lato B. I tre footprint J1/J2/J3 della baseline non hanno modelli 3D associati. Mancano anche sagoma e assieme della figlia e i modelli d'ingombro dei cavi.

## Fissaggi e raffreddamento passivo

| Foro | Centro XY | Bordo PCB più vicino / distanza dal centro | Uso da verificare |
| --- | --- | --- | --- |
| H8101 | (53,00; 4,00) | Nord / 4,00 | Figlia |
| H8102 | (83,00; 3,00) | Nord / 3,00 | Figlia |
| H8103 | (21,00; 3,00) | Nord / 3,00 | Staffa o case |
| H8104 | (20,25; 9,00) | Nord / 9,00 | Staffa o case |
| H8105 | (70,20; 34,00) | Sud / 6,00 | Staffa o case |

Tutti e cinque sono NPTH da Ø2,20 mm. Le riserve nominali da Ø5,40 sono poligoni con ingombro assiale di circa 5,421 mm, su sei strati rame. Nei siti H8102 e H8103 restano circa **0,290 mm in pianta** fra riserva e bordo. Le regole escludono piste, vie e riempimenti, mentre consentono footprint e pad. Il controllo separato sui courtyard di entrambi i lati e sulle piazzole degli altri footprint rileva zero sovrapposizioni nei cinque siti. La geometria H8104/H8105 viene dal PCB misurato. Le tabelle del vecchio studio dei soli cerchi di riserva sono storiche. Definire diametro reale di vite, rondella, distanziale e sede nel case, accesso dell'utensile, ingaggio della filettatura, isolamento e tolleranze.

U1 RK3562 è sul fronte a (43,00; 20,00), con disegno F.Fab fra (36,00; 13,00) e (50,00; 27,00) e courtyard fra (35,705; 12,705) e (50,295; 27,295). Il segmento H8104–H8105 passa a circa **0,35 mm** dal centro di U1 e attraversa anche le proiezioni dei courtyard frontali di **U2 LPDDR4** e **U5 PHY**, rispettivamente (24,655; 1,155) → (35,345; 16,845) e (59,975; 27,975) → (66,025; 34,025). Una staffa su quei fissaggi richiede rilievo in Z o sagoma che scavalchi i componenti e una battuta/compressione controllata su U1. Il retro ospita U8001 eMMC, U25 Wi-Fi, passivi e saldature. Un percorso termico verso fondo o pareti va verificato con sezioni del case e isolamento elettrico. Sono ancora da definire dissipatore o piastra, altezza dei componenti montati, TIM, spessori, pressione e flessione. Misurare temperature di SoC, PMIC, PHY ed eMMC in case chiuso, nelle condizioni ambientali e di carico definite, con e senza figlia, oltre a temperatura superficiale ed eventuale throttling. Il display non fa parte del percorso termico proposto.

## Display e controllo

Il pannello di riferimento DS1 Wisevision N096-1608TBBIG11-H13 ha un corpo da **27,95 × 13,50 × 1,50** e area attiva da 21,70 × 10,80. Nel PCB misurato manca DS1. Il coupon separato usa tredici land a passo 0,70, distanza di 8,40 fra i centri estremi. La prova sul retro mette il centro della fila a (23,75; 35,25), a 4,75 dal bordo sud. Questa quota descrive i contatti del coupon. La posizione del corpo in relazione a finestra, cavi, fissaggi e piastra termica richiede una sezione del flex, compresi raggio di piega e spessori dell'incollaggio. Confermare il metodo di collegamento e la sequenza di montaggio, nonché protezione del vetro e accesso di servizio. [Disegno Wisevision rev. B](../../reference/display-C2890616.pdf) · [Studio di attacco e coupon DS1](../experiments/display-component-review-parallel/README.md)

Il comando a cinque vie TM-4175-B-A è il riferimento dello studio di ingombro, corpo nominale **7,50 × 7,50** in pianta. Nella baseline manca una posizione del comando. Verificare quota e corsa dell'attuatore, diametro del cappuccio, impronta di battuta sul case, spazio per montaggio e giochi necessari per le direzioni e la pressione centrale. Le quote preliminari del pannello e del comando non fissano la geometria del frontale. [Studio di ingombro a 80 × 30](../experiments/enclosure-80x30/README.md)

## Antenna interna

La baseline contiene il connettore U.FL J2001 e il selettore R2001. Il candidato interno W3006 non è montato nel CAD misurato. Il corpo da 10 × 3,2 × 1,5 non rappresenta lo spazio RF. Lo studio Layout 1 usa l'apertura a gradino da **11,60/12,10 × 6,25** sui piani di riferimento e una riserva di **18,29 mm** lungo bordo sulle proiezioni che includono la coda del feed. La coda è ricavata dal disegno con guardia da 0,12 mm. [Studio e quote W3006](../experiments/internal-antenna/README.md)

Sul PCB corrente sono state campionate **1.496 pose** lungo i quattro bordi a passo 0,25 mm e sui due lati. **398** non intercettano connettori, grandi package fissati nello screening e riserve M2. **Zero** di queste pose risultano libere da tutti i courtyard e da piste/vie nelle proiezioni usate. Il minimo per componenti è nord, offset 0,00 dal bordo ovest, lato B, con 12 courtyard e 142 piste/vie, incluse reti VBUS. Il minimo per piste/vie è sud, offset 0,00 dallo stesso bordo, lato F, con 97 oggetti e 15 courtyard. Sono risultati di ricerca locale su geometria fissa. Lo screening non contabilizza i riempimenti, il volume del case, la figlia o il dissipatore. Stabilire una finestra in materiale idoneo priva di metallo sul percorso d'irradiazione, verificare anche vite, piastra e cavo, poi controllare adattamento e prestazioni a 2,4/5 GHz nell'assieme definitivo. Separatamente, per J2001 verificare instradamento e fissaggio del coassiale nel case. [Geometria del coupon di rispetto RF](../experiments/phy-power-parallel/w3006-complete-edge-reservation.json)

## Riproduzione e limiti

Dalla root, con KiCad 10 installato sul Mac:

```sh
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
HW=hardware/phoenix-g1
BOARD="$HW/migration-rk3562/experiments/phy-power-parallel/runs/batch13-pwr-local/phy-joint.kicad_pcb"
"$PY" "$HW/migration-rk3562/review/measure-batch13-mechanics.py"
"$PY" -m unittest discover -s "$HW/tools" -p test_mount_component_reservations.py
"$PY" -m unittest discover -s "$HW/tools" -p test_w3006_layout1_geometry.py
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --format json -o /tmp/phoenix-mech-drc.json "$BOARD"
```

I due test passano. Il DRC rieseguito rileva 121 segnalazioni `via_dangling` e 294 elementi non connessi, Le 121 firme delle segnalazioni coincidono con quelle del checkpoint. Il controllo geometrico è in pianta e la verifica delle sezioni 3D, delle tolleranze, dei carichi meccanici e termici e delle prestazioni RF richiede un assieme definito e prove fisiche.
