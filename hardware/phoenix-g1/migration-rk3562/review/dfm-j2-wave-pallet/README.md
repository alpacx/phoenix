# DFM-J2-WAVE-PALLET

Sul checkpoint LCSC, nessuna geometria di finestra passante in pianta può esporre tutti i 16 land PTH di J2 e schermare i componenti rifusi con i margini richiesti. Già a disallineamento zero, la finestra nominale minima interseca aperture B.Mask di C2002, C2008, C2009, C431 e U23. I casi P2/C2002.1 e SHIELD1/U23.8 lasciano rispettivamente **0,488 e 0,478 mm** tra il land PTH e la maschera SMD, contro **0,750 mm** necessari alla sola finestra nominale. I due casi falliscono anche imponendo soltanto 0,50 mm di sovrametallo e azzerando il disallineamento.

[Pianta quotata delle tre ipotesi](pallet.svg) · [Misure e punti di minima distanza](measurements.json) · [Script](study.py)

## Geometria e criterio

Studio sul retro in coordinate PCB assolute in mm, con Y crescente verso il basso. Area x68–90, y10–30 e datum J2 a (76,700; 20,000). Il PCB misura 90 × 40 mm. Una finestra sagomata deve contenere almeno il contorno del land dilatato di **0,75 mm** (0,50 mm di esposizione più 0,25 mm di traslazione radiale). Per il lato opposto del budget, la stessa tolleranza può spostare la finestra verso l'ostacolo. Fra land e ostacolo occorrono quindi **2,00 mm** per garantire **1,00 mm** di appoggio a ogni traslazione ammessa. Le due verifiche coprono gli estremi opposti dello stesso inviluppo di registrazione.

L'appoggio è valutato fino al contorno B.CrtYd nativo, con verifica separata rispetto a B.Mask dei pad già saldati. La tabella usa la distanza minima poligonale e mostra l'appoggio residuo lungo la direzione critica. Un valore negativo indica intrusione possibile nel contorno. B.Cu identifica la geometria dei land e il rame retrostante. La pianta disegna i tratti B.Cu locali e le aperture SMD B.Mask. Il JSON include le 31 vie che raggiungono il retro e le loro impostazioni di tenting. La valutazione dei pad usa la geometria nominale KiCad con tolleranza di poligonalizzazione di 1 µm. I deficit sono quote planari, valide per finestre passanti nel piano di appoggio.

| PTH | Centro X / Y (mm) | Foro Ø (mm) | B.CrtYd più vicino | Land–contorno (mm) | Appoggio peggiore (mm) | Deficit su 1 mm (mm) |
|---|---|---:|---|---:|---:|---:|
| P1 | 69,810 / 25,720 | 0,910 | C2002 | 0,523 | −0,477 | 1,477 |
| P2 | 72,350 / 24,440 | 0,910 | C2002 | 0,343 | −0,657 | 1,657 |
| P3 | 69,810 / 23,180 | 0,910 | U25 | 1,053 | 0,053 | 0,947 |
| P4 | 72,350 / 21,900 | 0,910 | C2008 | 0,483 | −0,517 | 1,517 |
| P5 | 69,810 / 20,640 | 0,910 | U25 | 1,053 | 0,053 | 0,947 |
| P6 | 72,350 / 19,360 | 0,910 | C2008 | 1,752 | 0,752 | 0,248 |
| P7 | 69,810 / 18,100 | 0,910 | U25 | 1,053 | 0,053 | 0,947 |
| P8 | 72,350 / 16,820 | 0,910 | C2009 | 0,483 | −0,517 | 1,517 |
| P9 | 69,810 / 15,560 | 0,910 | C443 | 0,803 | −0,197 | 1,197 |
| P10 | 72,350 / 14,280 | 0,910 | C443 | 1,035 | 0,035 | 0,965 |
| 11 | 83,590 / 26,630 | 1,100 | U23 | 5,866 | 4,866 | 0 |
| 12 | 83,590 / 24,090 | 1,100 | U23 | 5,879 | 4,879 | 0 |
| 13 | 83,590 / 15,910 | 1,100 | C434 | 3,810 | 2,810 | 0 |
| 14 | 83,590 / 13,370 | 1,100 | C434 | 2,200 | 1,200 | 0 |
| SHIELD0 | 75,640 / 12,260 | 1,700 | C431 | 0,306 | −0,695 | 1,695 |
| SHIELD1 | 75,640 / 27,740 | 1,700 | U23 | 0,196 | −0,805 | 1,805 |

P1 ha land quadrato da 1,524 mm. P2–P10 hanno land circolare da Ø1,524 mm, 11–14 da Ø1,700 mm e SHIELD0/1 da Ø2,159 mm. La minima distanza da Edge.Cuts sul lato X90 è 4,810 mm nominali e 4,560 mm al disallineamento massimo, presso 11–14. I due NPTH da Ø3,250 mm a (78,700; 14,290) e (78,700; 25,720) sono fuori dall'unione minima nominale. Se la dima deve mantenerli asciutti, a 0,25 mm di traslazione le aperture SHIELD0/1 possono invaderli di 0,033 e 0,039 mm. Riservare anche 1 mm di appoggio intorno a quei fori comporterebbe deficit di 1,033 e 1,039 mm. I NPTH sono esclusi dai terminali da saldare.

## Ipotesi provate

| Finestra | Aperture distinte dopo l'unione | Esito |
|---|---:|---|
| Rettangolo unico | 1 | Espone entrambi i NPTH e i pad posteriori di sette componenti. |
| Sei rettangoli per file, coppie 11–14 e schermi | 3 | Tre sovrapposizioni fondono le due file P e i due schermi. Restano aperture nominali sui pad posteriori di cinque componenti e sui due NPTH. |
| Apertura minima sagomata per ciascun terminale, con unione delle sovrapposizioni | 5 | Espone già nominalmente pad SMD dei cinque componenti citati. Elimina l'esposizione nominale dei NPTH. |

Ogni altra apertura ammissibile nello stesso modello deve contenere l'unione delle sagome minime. Una modifica di forma, numero o posizione delle sole finestre non può recuperare le intersezioni già presenti in quell'unione.

## Quote da passare all'assemblatore

| Terminale / pad rifuso | Punto sul land J2 (X; Y) | Punto su B.Mask SMD (X; Y) | Invasione nominale minima (mm) | Invasione peggiore (mm) | Deficit rispetto all'appoggio da 1 mm (mm) |
|---|---|---|---:|---:|---:|
| P2 / C2002.1 | (72,350; 25,202) | (72,350; 25,690) | 0,262 | 0,512 | 1,512 |
| SHIELD1 / U23.8 | (75,640; 26,661) | (75,640; 26,183) | 0,272 | 0,522 | 1,522 |

Il deficit massimo rispetto al contorno del componente è circa **1,805 mm** presso SHIELD1/U23, con il punto sul B.CrtYd a (75,598; 26,465). Usare queste quote per la scelta del processo con l'assemblatore. Restano da verificare la sporgenza reale dei terminali e dei perni, la geometria verticale della dima e l'accesso e il comportamento del bagno o dell'ugello. Per le sporgenze di J2, vedere la [revisione degli ingombri](../mech-connector-envelopes/README.md).

## Riproduzione

Prenotazione di sola analisi sul ramo `feature/dfm-j2-wave-pallet`, commit padre `05edd72d95b0bad27e5ba192d080906c7157665b`. Il manifest [LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. Il PCB della copia ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` prima e dopo.

Dalla root, con KiCad CLI e Python con `pcbnew` 10.0.7. Preparare una copia privata almeno del run LCSC, delle librerie del suo `fp-lib-table` e, per la verifica USB, del selettore e dei padri indicati dal suo script. Preservare i percorsi relativi nel run LCSC. Nella copia, risolvere anche gli URI assoluti storici del `fp-lib-table` del selettore verso le librerie corrispondenti. L'esempio assume che `COPY` punti alla directory `experiments` privata e `OUT` a una directory di lavoro privata esistente.

```sh
LOT=hardware/phoenix-g1/migration-rk3562/review/dfm-j2-wave-pallet
L="$COPY/phy-power-parallel"
R="$L/runs/eth-cfg-ext-lcsc"
B="$R/phy-joint.kicad_pcb"
kicad-cli pcb drc --format json -o "$OUT/drc-replay.json" "$B"
kicad-cli pcb export gerbers --layers B.Cu,B.Mask,B.CrtYd,Edge.Cuts -o "$OUT/cam/" "$B"
kicad-cli pcb export drill --excellon-separate-th -o "$OUT/cam/" "$B"
python3 "$LOT/study.py" "$B" "$L/layout-eth-cfg-ext-lcsc.json" \
  "$R/drc.json" "$OUT/drc-replay.json" "$OUT/cam" "$OUT/study"
python3 -B "$COPY/usb-current-selector/verify_layout_delta.py" \
  "$L/layout-eth-cfg-ext-lcsc.json" --output "$OUT/usb-replay.json"
```

Il DRC ricalcolato coincide per tipo, severità, UUID e coordinate delle 121 firme `via_dangling`. Per le 289 unioni aperte su 189 reti coincide il conteggio per rete. Il ricalcolo sceglie in parte estremi diversi per le guide di collegamento. Il verificatore USB riproduce byte per byte il report del checkpoint con 917 coppie layout e 4 USB. La foratura PTH/NPTH e i flash di J2 sono stati confrontati con le esportazioni KiCad. Chiusure elettriche nette del lotto **0**.
