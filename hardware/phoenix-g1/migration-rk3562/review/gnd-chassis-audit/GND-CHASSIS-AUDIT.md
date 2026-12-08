# GND-CHASSIS-AUDIT

Il padre accettato `eth-cfg-ext` ha **due collegamenti CHASSIS aperti** nel DRC archiviato. Gli estremi sono J2.P10–J2.SHIELD1 e J2.SHIELD0–J2.P10. Il PCB salvato contiene i tre pad PTH sulla stessa net, senza piste, vie separate o zone CHASSIS. Batch13 mostra le stesse geometrie, gli stessi UUID e gli stessi due aperti. Il piano GND riempito arriva a circa **0,2005 mm** dal rame delle tre piazzole su In1.Cu e In4.Cu. La pista F.Cu di ETH_CENTER_TAP passa a **0,2305 mm** dal bordo di SHIELD1. Sono distanze CAD nominali.

## Schema, PCB e DRC

J2 è l’HanRun HR911130A. Il foglio integrato `ethernet-magnetics.kicad_sch` collega P10, SHIELD0 e SHIELD1 tramite tre etichette globali CHASSIS. Il PDF HanRun rev. A, p. 1, mostra P10 al lato esterno del condensatore interno da 1000 pF / 2 kV della terminazione lato cavo con quattro resistenze da 75 Ω. P1 è il nodo comune dei center tap lato chip. Sul PCB J2.P1 va a C531.1 su ETH_CENTER_TAP e C531.2 è GND. C531 è **1 µF / 10 V**, fra ETH_CENTER_TAP e GND. I 32 segmenti F.Cu del center tap, per 12,511943 mm di asse, formano una catena di estremi da J2.P1 a C531.1 in entrambi i checkpoint. I registri di verifica archiviano anche la coppia GND C531.2–U20.2. Lo schema assegna a CHASSIS solo i tre terminali di J2. Il PCB contiene solo i rispettivi anelli e barilotti su questa net.

| Oggetto | UUID del simbolo schematico | UUID del footprint PCB |
| --- | --- | --- |
| J2 | `13e69efb-d133-590d-b9c0-a1be5b32f5e6` | `e2f9d6d8-7146-45a2-9032-f7472ef6798d` |
| C531 | `6a5be90e-0c8f-50dc-b7d1-9b28455e0d24` | `cef69a4a-87e4-4813-9ea5-c0cb35a988b8` |

I path dei footprint terminano con gli UUID dei rispettivi simboli, nello stesso foglio gerarchico `15c9f24c-d00d-50ae-8a5a-a91f13fb14d1`. I centri schematici dei pin CHASSIS, nel foglio, sono P10 (81,28; 113,03), SHIELD0 (81,28; 118,11) e SHIELD1 (81,28; 120,65). Lo script segue i fili da questi punti alle etichette. La netlist XML archiviata conferma valori, UUID dei simboli e appartenenze dei pin. È un export Eeschema 10.0.7 del progetto integrato, datato **8 novembre 2026 alle 13:07:41**. L’associazione al padre datato 1 dicembre è verificata con foglio sorgente, path dei footprint e net dei pad del PCB padre.

### Piazzole e aperture

XY assoluti KiCad in millimetri. J2 è su F.Cu, con posa (76,700; 20,000), rotazione −90°. I tre pad CHASSIS sono circolari, metallizzati passanti, su tutti e sei gli strati Cu con `remove_unused_layers no`. La tabella riporta il diametro esterno nominale del rame e la quota foro salvata nel PCB.

| Pad J2 | Centro PCB (X; Y) | Rame Ø | Foro Ø | UUID del pad in PCB e DRC |
| --- | --- | ---: | ---: | --- |
| P10 | (72,350; 14,280) | 1,524 | 0,909980 | `1aa0b31e-3491-44dd-b766-2d682bec9e76` |
| SHIELD0 | (75,640; 12,260) | 2,159 | 1,700022 | `4ca2842a-500c-40c7-bda0-e18920f251ae` |
| SHIELD1 | (75,640; 27,740) | 2,159 | 1,700022 | `bf8f7714-7a15-4061-b382-88289b61002c` |

| Aperto archiviato | Riscontro |
| --- | --- |
| P10–SHIELD1 | `unconnected_items`, severità `error` |
| SHIELD0–P10 | `unconnected_items`, severità `error` |

Gli UUID sopra sono quelli degli estremi. I record del DRC archiviato identificano entrambi i pad PTH per ogni aperto. I due record descrivono le due unioni minime per collegare tre isole della stessa net. SHIELD0–SHIELD1 è una terza coppia geometricamente misurabile, inclusa qui per l’integratore. I DRC di batch13 (29 novembre 2026) ed eth-cfg-ext (1 dicembre 2026), entrambi KiCad 10.0.7, archiviano rispettivamente 295 e 289 `unconnected_items` complessivi, oltre a 121 violazioni `via_dangling` in ciascuno.

### Distanze e adiacenze nominali

| Coppia CHASSIS | Centro–centro | Bordo rame–bordo rame | Bordo foro–bordo foro |
| --- | ---: | ---: | ---: |
| P10–SHIELD0 | 3,860635 | 2,019135 | 2,555634 |
| P10–SHIELD1 | 13,856251 | 12,014751 | 12,551250 |
| SHIELD0–SHIELD1 | 15,480000 | 13,321000 | 13,779978 |

| Pad CHASSIS | Al GND riempito In1 / In4 | Alla pista F.Cu ETH_CENTER_TAP | Al pad circolare J2 più vicino di altra net | Al bordo del foro meccanico NPTH J2 più vicino | Alla linea Edge.Cuts più vicina |
| --- | ---: | ---: | --- | --- | ---: |
| P10 | 0,200500 / 0,200500 | 10,651327 | P8 ETH_MDI3_P, 1,016000 | (78,700; 14,290), 3,963008 | 13,518000 |
| SHIELD0 | 0,200499 / 0,200499 | 13,113088 | P8 ETH_MDI3_P, 3,781462 | (78,700; 14,290), 0,967625 | 11,180500 |
| SHIELD1 | 0,200499 / 0,200499 | 0,230500 | P2 ETH_MDI0_P, 2,818339 | (78,700; 25,720), 0,962106 | 11,180500 |

Le colonne partono dal bordo esterno del rame CHASSIS. Per due cerchi lo script sottrae i raggi dalla distanza fra centri. Per la pista rettilinea usa la distanza minima dall’asse, meno il raggio del pad e la semilarghezza della traccia, cioè la distanza dalla capsula di rame. La pista adiacente a SHIELD1 è larga 0,300 mm, corre da (74,775; 29,200) a (78,775; 29,200) e ha UUID `af25e182-bfc5-4867-8af4-927e607fd531`. Per il piano usa il punto più vicino del contorno del riempimento GND salvato, ottenuto per proiezione sui lati del poligono con controllo interno/esterno per parità. Rame e contorni sono nominali. L’ultima colonna usa l’asse della linea Edge.Cuts nel PCB rettangolare 90 × 40 mm. La tabella ha un perimetro di misura selettivo e non calcola la minima distanza globale da ogni oggetto rame, né la distanza lungo una superficie o attraverso il materiale.

I soli due riempimenti rame del file sono associati a GND su In1.Cu e In4.Cu. Le altre cinque zone sono riserve meccaniche H8101–H8105. Nei due checkpoint, entrambi i piani GND contengono i punti medi dei collegamenti rettilinei esaminati storicamente P10–SHIELD0 e SHIELD0–SHIELD1, rispettivamente (73,995; 13,270) e (75,640; 20,000). È un riscontro in XY sul riempimento effettivo, circoscritto ai due punti medi.

## Tentativi precedenti

- `ethernet-chassis-clearance.json` e `chassis-batch4-clearance.json` avevano esaminato la proiezione a sei strati di collegamenti diretti da 1 mm su PCB precedenti. Entrambi i collegamenti proiettati incontravano GND In1/In4 e avevano altro rame nelle vicinanze. Lo studio dichiarava una distanza esplorativa di 2 mm. Le lunghezze di P10–SHIELD0, 3,919311 mm nel primo studio e 3,860635 mm nel secondo, appartengono a due geometrie di PCB distinte. La quota centro–centro del padre coincide con la seconda.
- `chassis-projected-routing.json` riportava zero siti di partenza e arrivo per entrambe le coppie con traccia da 1 mm e clearance proiettata da 2 mm. `ethernet-chassis-perimeter.json` ha esplorato rame fisso senza piani, su griglia da 0,1 mm e traccia da 1 mm. A 2 mm i terminali risultavano bloccati, mentre a 0,508 mm c’erano stati raggiungibili senza un percorso completo per entrambe le coppie. Questi tentativi rimasero sperimentali. Gli strumenti sorgente associati sono `ethernet_chassis_clearance.py`, `screen_projected_chassis_paths.py` e `screen_chassis_perimeter.py` in `hardware/phoenix-g1/tools`.

Il risultato descrive lo stato della bozza CAD e le vicinanze dei conduttori. Le aperture sono di connettività di scheda. L’eventuale continuità metallica fra le linguette dello schermo, il collegamento al contenitore e il comportamento del montaggio con cavo dipendono dall’assieme fisico. La specifica 2 kV citata nel disegno HanRun riguarda il condensatore interno, mentre il progetto del PCB e dell’assieme richiede una qualifica indipendente dell’isolamento e dell’EMC. Il lotto ha svolto confronto CAD offline e consultazione del DRC storico, senza simulazioni o prove fisiche.

## Fonti e riproduzione

- Revisione sorgente `51e8af1`. Percorso esperimenti `hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel`. `layout-eth-cfg-ext.json` identifica `runs/eth-cfg-ext/phy-joint.kicad_pcb`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. `layout-batch13.json` identifica `runs/batch13/phy-joint.kicad_pcb`, SHA-256 `c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90`. Le evidenze DRC provengono dai rispettivi `runs/*/drc.json`.
- Nella migrazione RK3562, `kicad/integrated/ethernet-magnetics.kicad_sch`, `review/integrated.xml`, la sezione connettore Ethernet di `README.md` e `review/gnd-batch13-via-audit.md`. Disegno del connettore in `hardware/phoenix-g1/reference/HR911130A.pdf`, p. 1.
- Eseguire dalla directory del lotto con il repository disponibile in lettura. Lo script usa la libreria standard Python, verifica entrambi gli SHA, stampa gli UUID, ricostruisce le appartenenze di schema e PCB e verifica i record DRC. Consuma il riempimento salvato. KiCad CLI e `pcbnew` erano indisponibili nell’ambiente, quindi manca una riesecuzione del DRC in questo lotto.

  ```sh
  python3 -B audit_chassis.py /Users/francesco/workspace/hw/phoenix
  ```

  Per confrontare con l’output consegnato:

  ```sh
  python3 -B audit_chassis.py /Users/francesco/workspace/hw/phoenix > chassis-audit-replay.txt
  cmp chassis-audit.txt chassis-audit-replay.txt
  ```
