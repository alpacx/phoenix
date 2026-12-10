# SECTION-USB · ripresa C1663 e lanci TX1

**SOSPESO.** Si può riprodurre il lancio locale U6.17–B.Cu insieme al selettore USB. Il lancio U6.16 al centro N prescritto toglie riferimento a due tratti fissi di CC_OUT1_N. I due condensatori di accoppiamento rimangono aperti. Il saldo è di **0 nuove chiusure su copia e 0 adottate**, con 287 aperture su 189 reti.

[Combinato P con selettore ricaricabile](combined-p-only/phy-joint.kicad_pcb) · [SHA-256 e conteggi per ciascuna copia](summary.json) · [Inventari prima dei delta, DRC, isole e piani](checks.zip) · [Gerber rame ed Excellon confrontati](artwork.zip)

## Padre e perimetro

La riga SECTION-USB del registro operativo coincide con quella pubblicata a `191eade183895d530b0c8e1a583a205b5d5a3703`, SHA-256 dell'intero BACKLOG `3c2006e0235a86ddb7159e835e045d8ab847a6c0f3c12699cd7c878063137ab5`. Indica *In lavorazione*, phoenix-server, feature/section-usb, nota `ADAPT-6e3d6444b09eb7c4`. Entrambi i lock SECTION-USB e zona-sezione-USB riportano lo stesso titolare, worktree e padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. Il manifest C1612+R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB padre di feature e origin/hardware ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

Il coupon usa l'intera finestra x17,45–20,00 e y16,55–19,10 mm concessa per C1663, i suoi due raccordi GND e i lanci indicati. La coda identificava SECTION-USB come esecutore, le altre sei sezioni server erano sospese e il Mac era fermo. Le copie sono state create in directory private nuove, modo 0700. Prima del taglio il replay del padre era terminato, senza file KiCad di blocco o file aperti rilevati sulla copia. L'ispezione dei processi copre l'ambiente visibile all'esecutore. Risorse all'avvio circa 3,0 GiB di disco disponibili, 9,3 GiB di memoria disponibile e 2 CPU. Ogni stadio ha salvato rete, UUID e geometria degli oggetti della finestra prima di scrivere il PCB.

La riserva storica USB di codex-root e quella dell'escape U1 delimitano il resto del corridoio. Le richieste per la posa della coppia fino a C601/C602 e per J1–U9 risultano aperte. Il subentro server sul lato periferiche conserva l'esclusione U1. La prova qui riaperta muove C1663. Le precedenti prove di riposizionamento muovevano C601/C602 o liberavano U19. I coupon MEMORY e la loro revisione CAM rimangono di competenza della relativa sezione.

## Confronto delle copie

| Copia ricaricata | Aperture | Firme DRC | Verifiche e causa |
|---|---:|---:|---|
| Padre e solo refill | 287 | 121 | 921 coppie, 1.681 pad assegnati e 572 isole. Refill byte-identico. |
| C1663 traslato, ritorno tagliato | 288 | 121 | 573 isole. Si perde la sola coppia pregressa C1663.2–C435.2. I due rami da 0,500 mm rimangono sul rail. |
| C1663 con ritorno ripristinato | 287 | 121 | Tutte le partizioni originali e 921 coppie ripristinate. |
| Solo P, U6.17 | 287 | 121 + 1 | Corona raggiunta su B.Cu, riferimento conservato sotto tutte le piste fisse. |
| Solo N, U6.16 | 287 | 121 + 1 | Corona raggiunta. Il refill perde 8,542 µm² sotto CC_OUT1_N su ciascun piano. |
| P+N come da nota | 287 | 121 + 2 | Entrambi gli accessi continui. Le due nuove firme sono via_dangling. Il difetto di N si ripete. |
| P+N con selettore | 287 | 121 + 2 | 921+4 coppie, partizioni confrontate col controllo selettore, stesso difetto. |
| P con selettore, consegnato | 287 | 121 + 1 | 921+4 coppie, riferimento conservato, unica firma nuova sulla via P. |
| Delta inverso dal doppio lancio | 287 | 121 | Tolti i lanci e il nuovo raccordo, ripristinati C1663 e i due segmenti originali. Refill e reload riproducono lo SHA-256 del padre. |

Il confronto usa tipo, severità, UUID e XY delle firme, conteggio delle aperture per rete e partizioni fisiche per UUID di pad. Nel confronto dei combinati il riferimento è il selettore da solo, SHA-256 `929369b6c5b24b1407d3b64fd0a10f39ab2e842b921ded2d177351e6e7a82cb9`. Il combinato P consegnato ha SHA-256 `6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f`. Il doppio lancio respinto è riproducibile nello stadio `launch`, SHA-256 `256f2c3d642116b5f4dd8d9d8545df212f1a3b46c4a923a58f5334661c5c8a06`.

## Piazzamento, rame e verifiche di fabbricazione

C1663, UUID `84a7e2b8-cdba-4e2b-8510-8476bf8391f4`, passa da (19,000; 18,000) a (19,000; 17,150) mm su B.Cu a 180°. I due rami fissi del rail conservano 0,141670 mm² di rame comune dentro l'impronta del vecchio land. Il nuovo pad 1 tocca direttamente il tronco da 0,500 mm. Il raccordo GND da 0,300 mm sostituisce `70c3d94a-d688-4b3a-839b-2a7ed19ca012` e `08cec948-ef41-4009-9e73-ae8161eed151`. Dal nuovo pad 2 (18,520; 17,150) alla via fissa (17,750; 16,950) misura 0,796 mm, entro 1,370 mm. Sul retro, la minima distanza fra courtyard passa da 0,615 mm verso C1648 a 0,690 mm verso C1653. Contorno, keepout, stackup, regole, altre pose, fori e percorsi preesistenti sono verificati rispetto al controllo di ogni stadio. [Contatti locali e vie GND](rail.json)

| Misura nominale | P da U6.17 | N da U6.16 |
|---|---:|---:|
| Centro PTH Ø0,450/0,200 mm | (18,450; 18,100) mm | (19,475; 18,600) mm |
| Asse del lancio F.Cu da 0,200 mm | 0,702966 mm | 0,704006 mm |
| Minimo corona–rame estraneo sui sei Gerber | 200,500 µm | 200,500 µm |
| Minimo foro–land estraneo | 367,289 µm verso C1107.2 | 400,625 µm verso U6.15 |
| Distanza dal centro della PTH GND connessa più vicina | 1,346 mm | 1,639 mm |

Lo scarto geometrico d'asse è 1,041 µm su 20 µm ammessi. L'anello nominale è 125 µm. Il margine di 0,500 µm sul minimo rame–rame è sui piani riempiti. Su B.Cu il minimo di N è 225,018 µm verso la pista +1V1_LPDDR4. Il confronto Excellon isola i due nuovi colpi PTH e conserva tutti i precedenti PTH e NPTH. I file di produzione nell'archivio servono a ripetere le misure nominali. Impedenza, comportamento dinamico del ritorno e tolleranze CAM rimangono da qualificare.

Sul doppio lancio, i poligoni ricaricati danno **8,5419255 µm²** di perdita di riferimento su ciascuno dei due tratti fissi CC_OUT1_N a x15,200 mm. Il tratto F.Cu è `0077e2d1-8f5b-42ad-9889-9858386b841b`, quello In3.Cu è `a5c41b70-9e38-48e7-9f32-53a05e55e2d3`. Una seconda misura integra direttamente i contorni X2 di padre e coupon nella fascia x15,100–15,300 e y18,000–18,800 mm, cancellando i bordi percorsi due volte. Risulta **8,5423933 µm²** persi sia su In1 sia su In4. La soglia della nota è zero. La prova singola individua N come causa sufficiente anche con P assente. I nuovi lanci hanno 0 µm² scoperti fuori dal rispettivo antipad terminale. Modificare la sola forma del lancio F.Cu lascerebbe nei piani la stessa PTH N prescritta.

## Classificazione della sezione

Il DRC nativo del padre e quello archiviato concordano su 287 aperture e 189 reti. La sezione contiene 32 aperture USB-C più due add-on, su 23 reti complessive. L'inventario fisico del padre e del doppio lancio verifica anche l'appartenenza di piste e vie alle isole dei pad. Soltanto MUX_TX1_P/N, USB_RX1_P e USB_RX2_P/N intercettano la finestra, ciascuna con **una sola isola**. Per questa verifica è stato usato un rettangolo d'ingombro conservativo per ogni oggetto. Anche con questo sovrainsieme nessuna coppia di isole si può unire aggiungendo rame interamente nella finestra. [Dettaglio per gruppo e interfaccia](../README.md#classificazione-delle-aperture) · [UUID, XY e controlli locali archiviati](../evidence.json)

| Gruppi del padre | Aperture | Esito nella ripresa |
|---|---:|---|
| USB2 J1–U9 | 3 | Bloccati DM e DP. Il lancio J1 e il ripristino del ponte DM, CC2 e ritorni U9 ricadono nella riserva connettore. |
| SS lato connettore, TX1/TX2 e RX1/RX2 | 16 | Bloccate le quattro coppie tra J1, clamp, mux o pad 2 dei condensatori. Servono le sedi esterne alla finestra e il riferimento lungo la coppia. |
| MUX_TX1 e MUX_TX2 verso i condensatori | 4 | P verificato localmente. N fallisce il criterio di riferimento. C601.1 e C602.1 sono a x10,98 e x11,48 mm. Anche i due gruppi remoti TX2 esulano dalla finestra. |
| Due USB2 e quattro SS verso U1 | 6 | Bloccati i lanci delle sei sfere isolate nell'escape U1 prenotato. |
| SOC_VBUS_DET e due domini analogici USB | 3 | Verificati partitore e banchi locali. I terminali U1.1P14, 1L14 e 1M15 richiedono l'escape U1. I rail condivisi VDDA_0V9 e VCCA_1V8 restano interfacce PWR. |
| ADDON_USB_DM/DP | 2 | Bloccati J3.19/21 verso U1.AE27/AE26. Il subentro sul lato periferiche esclude le due uscite U1. |
| Orientamento, CC, VBUS e ritorni locali | 0 dedicate a questi gruppi | Conservate le isole dei pad CC1/2, orientamento, enable, VBUS_RAW/PROTECTED, GND locale e USB_SHIELD. La continuità galvanica di CC_OUT1_N supera il controllo anche nelle copie respinte per il riferimento. |

## Riproduzione

Dalla radice del repository sul server ARM64 con KiCad 10.0.7 installato, il comando crea una nuova directory privata, estrae gli input da Git e scrive i PCB di ogni stadio, i DRC, i due archivi e il riepilogo.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/c1663/run-server.sh
```

Con KiCad CLI e Python pcbnew 10.0.7 nativi, eseguire prima il [replay del padre](../replay.sh), quindi passare la directory stampata a [run.sh](run.sh). Il lettore Gerber riutilizza il parser della revisione MEMORY `b01aa057` estraendone il solo sorgente da Git. In `checks.zip`, ogni directory contiene `before.json` registrato prima del delta e `check.json` dopo il reload. Le coordinate di rame sono in mm salvo le chiavi con suffisso `_nm`. Per `artwork.zip` si escludono soltanto le righe data dalla rappresentazione X2/Excellon. Il confronto tra replay usa l'intero contenuto dei PCB e degli archivi.

Tre esecuzioni su copie private hanno dato gli stessi otto SHA-256 di stadio, lo stesso combinato consegnato e archivi identici byte per byte. Anche il refill del PCB nella struttura di consegna con la tabella librerie relativa ha restituito lo stesso SHA-256, 122 firme e 287 aperture. Il tempo CAD trascorso dalla prima copia al confronto conclusivo è **0,2481 h** (14 min 53 s, 19:42:18–19:57:11 UTC del 10 dicembre 2026), inclusi preparazione, controlli, export e replay sovrapposti.
