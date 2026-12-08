# IO-LCD-RESET-RETURN

Sul PCB accettato `eth-cfg-ext`, l’asse di LCD_RESET_N attraversa un vuoto di **0,849943 mm** sul riferimento In4.Cu. Il tratto corre su In3.Cu a **Y = 19,325 mm**, da **X = 35,149971 mm** a **X = 34,300028 mm** nel verso da U1.N2. L’intero intervallo è già privo di GND nel riempimento salvato di batch9, prima del raccordo. Le altre sei interruzioni dell’asse, per complessivi **2,584220 mm**, si trovano alle tre transizioni. Il padre ripete gli intervalli sull’asse misurati con lo stesso metodo su batch10.

## Geometria ricaricata

Coordinate assolute KiCad e lunghezze in millimetri. Riferimenti geometrici assegnati secondo il criterio dello studio batch10. Le due facce esterne e le quattro facce interne sono indicate in ordine dal fronte al retro.

| Strato | Funzione nella verifica | Segmenti della rete | Asse totale | Asse del raccordo batch10 | Asse scoperto | Bordi scoperti − / + sul raccordo |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| F.Cu | Segnale con riferimento In1.Cu | 69 | 6,805549 | 1,632843 | 0,851000 | 0,827431 / 0,827431 |
| In1.Cu | Riempimento GND di riferimento | 0 | — | — | — | — |
| In2.Cu | Segnale con riferimento In1.Cu | 21 | 11,420637 | 11,420637 | 0,851000 | 0,827431 / 0,827431 |
| In3.Cu | Segnale con riferimento In4.Cu | 30 | 5,756981 | 5,756981 | 1,732163 | 1,716290 / 1,915010 |
| In4.Cu | Riempimento GND di riferimento | 0 | — | — | — | — |
| B.Cu | Estremo dei barilotti passanti | 0 | — | — | — | — |
| **Totale** | Larghezza tracce 0,20 mm | **120** | **23,983166** | **18,810460** | **3,434163** | |

I 120 segmenti e le tre vie della rete hanno gli stessi blocchi S-expression in batch10 e nel padre, inclusi UUID, coordinate, larghezze e strati. Nessun segmento con coppia di estremi duplicata, anche a verso invertito. Il raccordo comprende 60 segmenti, riconciliati con il piano batch10 entro 1 nm. Quattro segmenti In3 condividono due vertici dove l’X salvata differisce di 1 nm dal piano. Gli altri 60 segmenti sono il tronco F.Cu già presente in batch9, lungo 5,172706 mm e interamente coperto sull’asse e sulle due parallele laterali misurate.

| Punto | X, Y | Geometria e contatto |
| --- | --- | --- |
| U1.N2 | 37,000; 19,500 | Pad F.Cu circolare Ø 0,250. Il primo segmento parte da (36,850; 19,375), a 0,195256 dal centro. Il pad e la calotta della traccia si sovrappongono nominalmente di 0,029744 lungo la congiungente. |
| Via 1 | 35,900; 19,175 | Passante F.Cu–B.Cu Ø 0,450 / foro Ø 0,200. Il segnale passa da F.Cu a In3.Cu e cambia riferimento da In1.Cu a In4.Cu. |
| Via 2 | 31,075; 21,425 | Stessa geometria. Il segnale passa da In3.Cu a In2.Cu e cambia riferimento da In4.Cu a In1.Cu. |
| Via 3 | 25,050; 30,350 | Stessa geometria. Il segnale passa da In2.Cu a F.Cu con riferimento In1.Cu su entrambi i lati. |
| Giunzione sul tronco F.Cu | 24,275; 30,350 | La traccia nuova termina a (24,450; 30,350). La distanza tra l’estremo e l’asse del tronco è 0,175, con sovrapposizione nominale delle sagome di rame pari a 0,025. |
| R1814.1 | 23,250; 32,240 | Pad F.Cu arrotondato, 0,540 × 0,640 nominali. Dal punto di giunzione 2,524949 di asse preesistente. |
| U21.5 | 24,680; 27,870 | Pad F.Cu ovale, 0,364 × 1,742 nominali. Dal punto di giunzione 2,647756 di asse preesistente. |

I totali degli assi di pista verso R1814.1 e U21.5 sono rispettivamente 21,335409 e 21,458216 mm. Ciò somma il raccordo e il ramo F.Cu di destinazione. Il conteggio esclude le distanze fra centri geometrici descritte ai contatti e lo sviluppo verticale nei barilotti. In1.Cu copre i tre centri pad, la proiezione della congiungente pad–lancio e quella fra estremità del raccordo e asse del tronco. Questa è una verifica locale delle proiezioni, con la connettività elettrica nel CAD documentata anche dalle prove di batch10.

## Intervalli scoperti sull’asse

La progressiva parte dall’estremo salvato (36,850; 19,375), cresce verso il tronco F.Cu e conserva la continuità in XY ai cambi di strato. Le coordinate racchiudono l’intervallo nel verso del segnale. La lunghezza include le svolte effettive della traccia.

| Traccia → GND | Entrata XY | Uscita XY | Progressive | Lunghezza | Riscontro in batch9 |
| --- | --- | --- | --- | ---: | --- |
| F.Cu → In1.Cu | (36,325500; 19,175000) | (35,900000; 19,175000) | 0,607343–1,032843 | 0,425500 | GND presente, transizione 1 |
| In3.Cu → In4.Cu | (35,900000; 19,175000) | (35,489183; 19,285817) | 1,032843–1,489562 | 0,456719 | GND presente, transizione 1 |
| In3.Cu → In4.Cu | (35,149971; 19,325000) | (34,300028; 19,325000) | 1,845004–2,694947 | **0,849943** | Intero intervallo già scoperto |
| In3.Cu → In4.Cu | (31,375874; 21,124126) | (31,075000; 21,425000) | 6,364323–6,789823 | 0,425500 | GND presente, transizione 2 |
| In2.Cu → In1.Cu | (31,075000; 21,425000) | (30,774126; 21,725874) | 6,789823–7,215323 | 0,425500 | GND presente, transizione 2 |
| In2.Cu → In1.Cu | (25,350874; 30,049126) | (25,050000; 30,350000) | 17,784960–18,210460 | 0,425500 | GND presente, transizione 3 |
| F.Cu → In1.Cu | (25,050000; 30,350000) | (24,624500; 30,350000) | 18,210460–18,635960 | 0,425500 | GND presente, transizione 3 |

Le lunghezze raggruppate in prossimità delle tre vie ricadono per 2,581141 mm nella loro impronta nominale di antipad (raggio 0,425 mm, pari a 0,225 + 0,200 mm). La differenza di circa 0,003079 mm si trova ai bordi degli antipad nel riempimento salvato. Il confronto prova che questi intervalli di transizione sono comparsi tra batch9 e batch10. La coincidenza geometrica è compatibile con le aperture delle vie, senza attribuire la forma dell’intero contorno a una singola operazione di riempimento.

Il bordo + su In3 intercetta anche un vuoto interamente preesistente fra (33,481173; 19,525000) e (33,358826; 19,525000), lungo 0,122348 mm, dove l’asse conserva GND. Si rileva inoltre un tratto di bordo + scoperto fra (35,475000; 19,200000) e (35,450000; 19,200000), lungo 0,025000 mm, vicino alla prima transizione e coperto in batch9. Questi sono intervalli lungo la parallela al bordo del segmento. I totali dei due bordi sommano i tratti retti con scostamento ±0,100 mm e usano il verso locale del raccordo. La misura del centro non comprende questi tratti di solo bordo.

## Confronto con batch10

| Segnale → riferimento | Campioni storici batch10 scoperti / totali | Oltre antipad storico | Oltre antipad, già scoperti | Frazione scoperta di asse nel padre, solo raccordo |
| --- | ---: | ---: | ---: | ---: |
| F.Cu → In1.Cu | 215 / 447 | 0 | 0 | 52,1% |
| In2.Cu → In1.Cu | 212 / 2.952 | 0 | 0 | 7,5% |
| In3.Cu → In4.Cu | 474 / 1.572 | 234 | 228 | 30,1% |

Le colonne storiche riportano i conteggi di `new-route-reference.json`. La frazione del padre deriva da lunghezze continue della sola linea centrale. La coincidenza della discontinuità è confermata dal confronto sullo stesso asse con i poligoni salvati di tutte e tre le revisioni. I conteggi per campione e i valori longitudinali usano unità e geometrie di misura diverse. Il controllo storico di continuità dei piani e di conservazione della copertura sotto il rame preesistente riguarda il confronto batch9–batch10, mentre l’incrocio del vuoto riguarda la traccia di reset nuova.

## Fonti e riproduzione

- La sorgente è la revisione `9a92220`. Nel registro `hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-eth-cfg-ext.json`, il PCB padre è `runs/eth-cfg-ext/phy-joint.kicad_pcb`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
- Nella stessa directory esperimenti, `layout-batch10.json` contiene la sequenza del raccordo e SHA-256 `1fe6896052b0771863760eadd5e8562b5b30747fc8ce7b2e832145d4bc7fabf4`. `layout-batch9.json` identifica il pre-raccordo, SHA-256 `98349181ef9526c58e81d855c31c91de07206d53e1698a1434c8754d805f4745`. I file dei due PCB si trovano in `runs/batch10` e `runs/batch9`.
- `hardware/phoenix-g1/migration-rk3562/README.md` descrive il checkpoint, con `runs/batch10/new-route-reference.json`, `verification.json`, `drc.json`, `hole-clearance.json` e `usb.json` come evidenze storiche. Ho consultato anche `hardware/phoenix-g1/tools/check_new_barrel_signal_references.py` per l’associazione pista–GND e la proiezione poligonale vicino ai fori, e `connect_control_groups.py` per il contesto dei raccordi di controllo. Nel sorgente non ho trovato un produttore dedicato a `new-route-reference.json`.
- Da questa directory, con il repository sorgente accessibile in lettura:

  ```sh
  python3 -B audit_lcd_reset.py /Users/francesco/workspace/hw/phoenix
  ```

  L’output riprodotto è in `lcd-reset-geometry.txt`. Lo script controlla i tre hash, rilegge la geometria KiCad 10 e interseca l’asse e due parallele laterali con i contorni dei `filled_polygon` GND di In1.Cu e In4.Cu. Tiene conto delle aperture interne tramite parità di attraversamento. Classifica via e vuoti con distanza geometrica e sovrapposizione agli intervalli batch9. Il software usa solo la libreria standard Python e scrive su stdout.

Le cifre a sei decimali riproducono le coordinate CAD e l’interpolazione geometrica. Il modello usa il riempimento salvato e il suo contorno discretizzato. Le parallele laterali rilevano le asimmetrie lungo i segmenti. L’area scoperta della sagoma completa alle svolte e presso le calotte resta fuori dalla misura. Le associazioni In1/In4 sono ipotesi geometriche del confronto. Restano da qualificare la corrente di ritorno fra i due piani, l’impedenza, l’effetto sulla forma d’onda del reset e il comportamento sul PCB fabbricato.

Questo lotto ha verificato la geometria del PCB salvato con un parser offline. L’ambiente non disponeva di KiCad CLI né di `pcbnew`, quindi DRC, prova di taglio e verifica del selettore restano evidenze storiche. Non sono state eseguite simulazioni o prove fisiche.
