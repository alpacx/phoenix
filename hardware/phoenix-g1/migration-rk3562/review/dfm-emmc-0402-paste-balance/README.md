# DFM-EMMC-0402-PASTE-BALANCE

**Esito per la review.** Sottoporre all’assemblatore un coupon A/B su C8002. Conservare come controllo la coppia simmetrica attuale e confrontarla con pad 1 nominale e pad 2 ridotto al 97% lineare, centrato. C8002 presenta il maggiore rapporto termico stimato (3,87 nello scenario nominale, 2,89–6,02 fra gli scenari con piani). La riduzione sul pad 2 verifica se una minore quantità di pasta sul terminale che il modello indica come meno dissipativo riduce la trazione durante la prima bagnatura. Confrontare volume SPI, ordine di bagnatura e frequenza di sollevamento del componente a parità di profilo e lega. L’effetto della riduzione resta da misurare. Conservare le aperture simmetriche per C8007, C8005, C8006 e C8004 nel confronto e monitorare anche C8006, secondo per sbilanciamento. Il coupon serve a decidere lo stencil di assemblaggio.

## Geometria e stampa

Il CAM privato individua due aperture nominali da 0,560 × 0,620 mm, raggio 0,140 mm, per ogni componente. Le quote sono in coordinate PCB, con pad 1 a x = 45,980 mm e pad 2 a x = 45,020 mm. B.Paste, B.Mask e i land B.Cu coincidono sui dieci pad. Nessun foro interseca i land. L’area utile è l’intersezione fra apertura traslata, maschera e rame del terminale, sottratti i fori. Il volume è l’area per lo spessore, a trasferimento geometrico unitario. Il rapporto area-pareti usa l’area dell’apertura prima della traslazione divisa per perimetro × spessore.

| Aperture pad 1 / pad 2 | Area centrata 1 / 2 (mm²) | Vol. nominale 1 / 2 a 100 µm (mm³) | Area-pareti 1 / 2 a 100 µm | Copertura minima 1 / 2 a ±50 µm XY |
|---|---:|---:|---:|---:|
| 100% / 100% | 0,33032 / 0,33032 | 0,03303 / 0,03303 | 1,559 / 1,559 | 84,69% / 84,69% |
| 100% / 97% | 0,33032 / 0,31080 | 0,03303 / 0,03108 | 1,559 / 1,512 | 84,69% / 81,90% |
| 100% / 95% | 0,33032 / 0,29811 | 0,03303 / 0,02981 | 1,559 / 1,481 | 84,69% / 80,01% |
| 100% / 90% | 0,33032 / 0,26756 | 0,03303 / 0,02676 | 1,559 / 1,403 | 84,69% / 75,25% |

Le percentuali di copertura hanno come denominatore i 0,33032 mm² nominali di ogni pad, anche quando si riduce l’apertura. Gli offset sono per asse e includono gli angoli diagonali. Le stesse geometrie valgono per tutti e cinque i componenti. La variante 95% resta a soli 0,014 punti percentuali dalla soglia e la 90% la manca. La variante 97% proposta misura 0,5432 × 0,6014 mm con raggio 0,1358 mm. A ±50 µm lascia 0,27974 / 0,27052 mm² utili e 0,02797 / 0,02705 mm³ a 100 µm. Lo scarto nominale di volume a centro è −5,91% sul pad 2.

| Offset massimo per asse | Copertura minima nominale | Copertura minima 97% |
|---|---:|---:|
| 0 µm | 100,00% | 94,09% |
| 25 µm | 92,32% | 89,35% |
| 50 µm | 84,69% | 81,90% |
| 75 µm | 77,16% | 74,51% |

Fra 80 e 150 µm il rapporto area-pareti del coupon scende da 1,948 a 1,039 sul pad 1 e da 1,890 a 1,008 sul pad 2. Il volume utile scala linearmente con lo spessore nel modello. A ±75 µm entrambi i pad scendono sotto l’80%, anche con aperture nominali. Per il coupon, il campo verificato è ±50 µm per asse e 80–150 µm di spessore con soglie 0,66 e 80%.

## Percorsi termici locali

| 0402 | y (mm) | Rete pad 1 | G1 / G2 nominali (mW/K) | G1/G2 nominale | Intervallo con piani |
|---|---:|---|---:|---:|---:|
| C8007 | 3,500 | EMMC_3V3 | 10,33 / 4,55 | 2,27 | 1,70–3,54 |
| C8005 | 5,500 | EMMC_IO_1V8 | 7,94 / 4,55 | 1,75 | 1,30–2,72 |
| C8006 | 7,000 | EMMC_IO_1V8 | 14,99 / 4,55 | 3,30 | 2,46–5,13 |
| C8004 | 9,000 | EMMC_IO_1V8 | 12,48 / 4,55 | 2,75 | 2,05–4,27 |
| C8002 | 11,000 | EMMC_IO_1V8 | 17,60 / 4,55 | 3,87 | 2,89–6,02 |

Ogni pad 2 raggiunge su B.Cu la via GND a x = 44,300 mm e alla stessa y del pad, con pista da 0,20 mm e via da 0,45/0,20 mm. L’intero anello modellato interseca il riempimento GND su In4 e In1 per tutte e cinque le vie. Il pad 1 raggiunge rami B.Cu da 0,50 mm. C8007.1 raggiunge anche la via da 0,65/0,30 mm a (46,000; 4,600) mm, separata dai piani GND. Il modello include l’anello sul retro e tralascia la conduzione di quella via verso altri strati. Gli altri pad 1 raggiungono il limite locale lungo le piste del rail.

Il modello stazionario applica un salto unitario di temperatura fra il land e i pozzi. Risolve la rete a quattro vicini del rame B.Cu per ciascuna rete, sottraendo i fori. I rami che raggiungono il contorno locale della mesh incontrano un pozzo. Le vie con contatti ai piani aggiungono un ramo in serie fino a In4, seguito dai percorsi verso In4 e In1 in parallelo, con propagazione radiale convenzionale fino a 2 mm. Per il rame si assumono 385 W/(m·K), spessori nominali esterno/interno 35/18 µm e metallizzazione foro 20 µm. Le quote nominali In4/In1 dal retro sono 0,20/1,40 mm su scheda da 1,60 mm. Sono ipotesi di studio in attesa dello stackup del fabbricante.

La mesh nominale ha passo 40 µm e semilato 1,40 mm entro x43–48 y2–13 mm. A 25 µm i rapporti cambiano al massimo di circa il 4,6%. Il modello ripete il calcolo con semilato 1,20 mm e con due combinazioni di spessori e profondità. La prova reale dipende anche da riscaldamento distribuito, rame oltre la finestra, dielettrico, altre vie, componente, pasta e profilo. Il controllo senza rami ai piani lascia G2 a zero nel modello perché il rame GND termina prima del bordo della mesh. In quella prova il rapporto è indefinito. Il risultato classifica la dissipazione locale e non predice la temperatura o il verso del sollevamento.

## Verifiche e riproduzione

Padre Git `fba395ff5b07623549204fd83775adf5aed7352e`. Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il manifest identifica il PCB precedente con SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La prenotazione in sola lettura limita le varianti alle aperture nel modello.

Il DRC nativo conserva tutte le 121 firme `via_dangling` e i conteggi delle 289 unioni aperte su 189 reti. La continuità verifica 917 coppie sul riempimento salvato e 917 dopo riempimento ricalcolato in memoria, con identici contatti locali ai piani. Le quattro coppie del selettore USB sono evidenza salvata del checkpoint. L’audit controlla 30 flash CAM e le sei forature delle vie raggiunte dal modello. Zero chiusure. La ripetizione su una seconda copia privata produce un JSON identico byte per byte. I risultati numerici e gli hash dei vincoli sono in [verification.json](verification.json).

Da root, con `KPY` impostato al Python dotato di `pcbnew` 10.0.7 e `CLI` a `kicad-cli` 10.0.7, usare una copia privata con librerie risolte. Impostare `KICAD10_FOOTPRINT_DIR` per le footprint standard. In un runtime isolato, usare i percorsi equivalenti visibili al runtime e una directory temporanea scrivibile.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
R=hardware/phoenix-g1/migration-rk3562/review/dfm-emmc-0402-paste-balance
L="$E/phy-power-parallel"
S="$L/runs/eth-cfg-ext-lcsc"
D=$(mktemp -d)
P="$D/phy-power-parallel/runs/eth-cfg-ext-lcsc"
mkdir -p "$P/cam" "$D/emmc-system/system/kicad" "$D/phy-compact-inductor/pcb"
cp "$S"/phy-joint.kicad_{pcb,pro,dru} "$S"/{fp-lib-table,drc.json,usb.json} "$L/layout-eth-cfg-ext-lcsc.json" "$P/"
cp -R "$E/emmc-system/system/kicad/"*.pretty "$D/emmc-system/system/kicad/"
cp -R "$E/phy-compact-inductor/Phoenix_Compact.pretty" "$D/phy-compact-inductor/"
cp -R "$L/hanrun-reviewed.pretty" "$D/phy-power-parallel/"
"$CLI" pcb drc --format json -o "$P/native-drc.json" "$P/phy-joint.kicad_pcb"
"$CLI" pcb export gerbers -l B.Paste,B.Mask,B.Cu,In1.Cu,In4.Cu -o "$P/cam/" "$P/phy-joint.kicad_pcb"
"$CLI" pcb export drill --excellon-separate-th -o "$P/cam/" "$P/phy-joint.kicad_pcb"
"$KPY" -B "$R/audit.py" "$P" > "$D/verification.json"
diff -u "$R/verification.json" "$D/verification.json"
```
