# SECTION-USB · riposa CC_OUT2_N e accessi TX1

**SOSPESO.** Sul combinato privato U6.16 e U6.17 raggiungono le rispettive corone su B.Cu. Il raccordo CC_OUT2_N conserva U6.26, R604.2 e R1104.1 nello stesso gruppo. Il nuovo accesso N termina ancora prima di C602.1 e quello P prima di C601.1. Saldo sulla copia **0 nuove chiusure, 287 aperture su 189 reti**. Saldo adottato **0**. [PCB verificato](combined/phy-joint.kicad_pcb) · [Misure e SHA-256](summary.json)

## Presa in carico e perimetro

Il registro nel worktree operativo e il BACKLOG pubblicato a `origin/hardware` (`01997d69f093e9c07b153c649a0c71d5e7a778a0`) coincidono byte per byte, SHA-256 `925539a9b769722e19a6492f2fe7cb97b1afdedffd3ad6a3a2e0e546e716c048`. La nota `ADAPT-b28f44a09b852dcb` riapre SECTION-USB su phoenix-server. Il branch feature riparte dalla consegna `cc32f251`. I lock SECTION-USB e zona-sezione-USB concordano su titolare, worktree e padre `f05e79f160033bfa8e4c2653f5d75797ff6f0c64`. La coda indica SECTION-USB quale esecutore. Le altre sei sezioni sono sospese. La revisione CAM MEMORY e il relativo combinato restano nel lotto MEMORY.

Il manifest C1612 + R1503 ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`. Il PCB adottato estratto da Git ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` su padre, feature e riferimento pubblicato. A è il combinato P con selettore della consegna C1663, SHA-256 `6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f`.

La prima ispezione rilevava 2 CPU, 9,3 GiB di RAM disponibile, 2,5 GiB liberi su disco e nessun processo CAD concorrente visibile. Ogni replay usa una directory nuova 0700. Prima dei delta si controllano lock KiCad e descrittori di scrittura visibili sulla sorgente privata. Gli inventari registrano UUID, reti, XY e ingombri nelle due finestre. La finestra CC copre x14,29–14,91 e y17,64–18,91 mm. La finestra N copre x18,69–19,72 e y18,39–18,91 mm. Le sagome, compresi i bordi del rame, rientrano nei rispettivi limiti. Restano valide le riserve USB lato connettore, STACK e l’escape U1. Il subentro server su IO/PERIPHERALS riguarda il lato periferiche. [Inventari precedenti ai delta e agli inversi](checks.zip)

## Prove ordinate

1. **Taglio diagnostico.** Rimossi soltanto la PTH CC_OUT2_N `20e1cef2-3fa0-4998-9b38-0d081df0b2dd`, il raccordo F.Cu `3fc8404e-9ae5-49b9-bfe0-265fc531642c` e quello In3.Cu `89f63eaf-ce04-4238-9cff-960dc841dac4`. U6.26 si separa da R604.2 e R1104.1, che restano uniti. Il taglio porta a 288 aperture, 574 isole e due firme temporanee `track_dangling`. Unica unione fisica persa, una ripristinata. Tutte le 921 coppie pregresse passano anche al taglio. Dei quattro controlli USB si interrompe soltanto U6.26–R1104.1.
2. **Ipotesi prioritaria, raccordi rettilinei.** Trasferita la PTH CC_OUT2_N da (14,600; 18,600) a (14,550; 18,600) mm e da Ø0,600/0,300 a Ø0,500/0,200 mm. Entrambi i raccordi da 0,200 mm arrivano al nuovo centro dai giunti originali, (14,800; 18,800) su F.Cu e (14,600; 17,750) su In3.Cu. La sola riposa ripristina le 573 partizioni e le 122 firme di A. Con il successivo lancio N la perdita storica sotto CC_OUT1_N passa da 8,549434 a 0 µm² su ciascun piano. Il nuovo raccordo rettilineo In3.Cu lascia però 1.020,844 µm² senza riferimento fuori dal proprio antipad. Combinato rettilineo scartato.
3. **Seconda ipotesi, piega nel solo raccordo In3.Cu.** Dopo l’inverso della prima prova, riusato il medesimo taglio inventariato. Su 6.594 pieghe campionate a passo 5 µm, 2.513 evitano interamente il vuoto esterno all’antipad. Scelta la massima distanza da tale vuoto fra i punti campionati, 45,186 µm, e a parità la lunghezza minore. Il giunto interno è (14,415; 18,185) mm, il percorso misura 0,909111 mm. I due tratti da 0,200 mm conservano l’UUID originale sul lato del giunto fisso e usano `7410f28e-b5e7-5725-b8ac-db761af76170` verso la PTH. Questa variante sostituisce gli stessi tre oggetti del padre. Il vertice aggiunge un segmento e conserva entrambi gli innesti e il foro della riposa. Il vuoto esterno terminale scende a zero.
4. **Doppio accesso sulla riposa con piega.** Il segmento F.Cu `63919fbf-500d-5bc2-b02b-84592d8b477b` parte da U6.16 (18,800; 18,800) mm e termina sulla PTH N `36e6c0d0-e8e2-560d-9883-f1569691d668` a (19,481; 18,625) mm, Ø0,450/0,200 mm. È il centro N già provato nella consegna precedente. La nuova ipotesi agisce sulla PTH CC_OUT2_N e sul suo raccordo dedicato. Le due piste testimone CC_OUT1_N, il lancio P e C1663 con i suoi rami conservano UUID e geometria.

| PCB dopo refill e reload | Aperture / reti | Firme DRC | SHA-256 |
|---|---:|---:|---|
| A, P + selettore | 287 / 189 | 122 | `6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f` |
| Riposa rettilinea | 287 / 189 | 122 | `f10d6118f85c635be715c96ea41975cd0e0aa717c65dcd6cd128c18532c77753` |
| Riposa rettilinea + N | 287 / 189 | 123 | `163305c9512fdb7200682f87b8b56a23e152e5a54650c09e36a5de2dfd5a9c39` |
| Riposa con piega | 287 / 189 | 122 | `ad3a7ac63893270c7b8c058ac04a8cf6229065a4f6c310e32403955bffd09cd4` |
| **Riposa con piega + N, consegnato** | **287 / 189** | **123** | `f0a7fc5cb7202b672cbcce1faa1ccc0baa8586a5344408af72496fb54183665d` |

Il padre adottato ripete le sue 121 firme. Entrambe le ripose conservano le 122 firme di A per tipo, severità, UUID e XY. Ciascun doppio accesso aggiunge soltanto `via_dangling` sulla nuova corona N. Dopo la riparazione coincidono tutte le partizioni dei 1.685 pad assegnati di A. Sul padre il controllo tiene conto delle riassegnazioni di pad previste dal selettore. Passano 921 coppie pregresse e quattro controlli USB. Entrambi gli inversi riproducono A byte per byte dopo refill e reload. I due lanci arrivano a B.Cu, con lunghezza N 0,703126 mm e P 0,702966 mm. Lo scarto fra lunghezze d’asse è 0,160 µm su un limite di 20 µm. [Firme, partizioni per pad, inventario delle aperture e misure dei due confronti](checks.zip)

## Riferimento e fabbricazione

Per distinguere il vuoto terminale proprio da quello contiguo, il replay esporta anche un coupon di misura con la stessa PTH CC, alle medesime coordinate, con outline, regole e zone GND del progetto e un ancoraggio GND remoto. Il massimo raggio del solo antipad misurato sul Gerber è 0,454388 mm. Sul PCB completo i vuoti adiacenti si uniscono, fino a 1,388081 mm dal centro. Per ciascun raccordo si interseca la sua larghezza piena con il vuoto effettivamente plottato e si sottrae solo il contorno del coupon. Per la piega si calcola l’unione delle due piste per contare il giunto una volta. Le proiezioni usano la poligonizzazione KiCad con errore esterno di 50 nm. [Gerber dei sei strati, dei due controlli di metrologia e forature](artwork.zip)

| Raccordo | Riferimento | Vuoto nel proprio antipad, µm² | Vuoto fuori, µm² |
|---|---|---:|---:|
| CC_OUT2_N F.Cu, entrambe le pose | In1 | 95.456,889 | 0 |
| CC_OUT2_N In3.Cu, rettilineo | In4 | 105.342,079 | 1.020,844 |
| CC_OUT2_N In3.Cu, piega consegnata | In4 | 105.953,385 | 0 |
| MUX_TX1_N F.Cu, lancio consegnato | In1 | 100.293,992 | 0 |

Confrontando la stessa riposa con piega prima e dopo N, nessuna delle **8.195 piste** perde rame di riferimento a larghezza piena, 5.122 proiettate su In1 e 3.073 su In4. Le geometrie delle piste corrispondono agli stroke plottati per strato, rete, estremi e larghezza. Un’integrazione razionale indipendente nella fascia x15,100–15,300 e y18,000–18,800 mm restituisce 0 µm² persi su entrambi i Gerber. Anche il confronto diretto fra A e il combinato finale conserva tutte le piste fisse e la copertura esterna dei raccordi. Piazzamento, fori meccanici, contorno, stack e impostazioni delle zone sono preservati.

| PTH | Minimo corona–rame estraneo sui sei strati, µm | Minimo foro–land estraneo, µm | Anello nominale / con disassamento ipotetico di 25 µm |
|---|---:|---:|---:|
| CC_OUT2_N | 200,499 | 425,000 | 150 / 125 µm |
| MUX_TX1_N | 200,500 | 376,011 | 125 / 100 µm |
| MUX_TX1_P | 200,500 | 367,289 | 125 / 100 µm |

Le soglie nominali sono 200 µm e 250 µm. Il minimo corona–rame cade sui piani riempiti. L’Excellon PTH mostra il trasferimento del solo colpo CC con cambio utensile 0,300→0,200 mm e il colpo N da 0,200 mm. Gli altri comandi di foratura e gli NPTH coincidono. Tolleranze di incisione e foratura del fabbricante, impedenza differenziale e prestazione USB fisica restano da qualificare.

## Classificazione della sezione

Il DRC del padre contiene 32 aperture dedicate USB-C e due add-on, su 23 reti. Sul padre, su A e sulle prove riparate, nessuna delle rispettive isole entra nella finestra CC. Nella finestra N entra soltanto l’isola U6.16. Lo screening include tutti gli oggetti con ingombro che intercetta ciascuna finestra. [Dettaglio per rete e gruppi di pad](checks.zip) · [Inventario delle interfacce](../README.md#classificazione-delle-aperture)

| Gruppo | Aperture | Esito e causa |
|---|---:|---|
| USB2 J1–U9 | 3 | Bloccati DM e DP. Il ponte J1.A7/B7, gli innesti J1.A6/B6, CC2 e i ritorni U9.3/8 richiedono la finestra J1–U9 riservata al titolare USB. |
| SS TX1, TX2, RX1 e RX2 lato connettore | 16 | Bloccate quattro aperture per gruppo. I contatti J1, i clamp U7/U8 e i terminali remoti richiedono posa appaiata e ritorni nel corridoio connettore. |
| MUX_TX1_N/P e MUX_TX2_N/P | 4 | Verificati gli accessi locali TX1 su B.Cu. C602.1 e C601.1 sono a x11,48 e x10,98 mm. I terminali TX2 sono esterni. Le connessioni ai condensatori richiedono la delega USB/STACK ancora aperta. |
| USB2 e SS lato U1 | 6 | Bloccati U1.AF27/AF26, AD26/AD27 e AB26/AB27 nell’escape U1 riservato. |
| SOC_VBUS_DET e due domini analogici | 3 | Verificati partitore e bypass locali. U1.1P14, 1L14 e 1M15 restano esterni. VDDA_0V9 e VCCA_1V8 richiedono anche l’interfaccia PWR. |
| ADDON_USB_DM/DP | 2 | J3.19/21 e U1.AE27/AE26 restano fuori dalle due finestre. Il subentro IO lato periferiche conserva la riserva U1. |
| Orientamento, protezioni, VBUS e ritorni locali | 0 dedicate a questi gruppi | Conservati CC1/2, selettore, gruppi VBUS_RAW e VBUS_PROTECTED, GND locale e USB_SHIELD. Le aperture remote di rail e massa rimangono nelle sezioni adiacenti. |

## Riproduzione

Dalla radice del repository sul server KiCad 10.0.7 ARM64 eseguire il comando seguente. Il replay estrae le librerie e il padre da Git, stampa la directory privata e vi produce gli stadi ricaricabili, entrambi gli inversi e i rapporti DRC. Il confronto degli archivi ignora esclusivamente le righe con data di generazione negli artwork.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-usb/cc-out2-antipad/replay.sh
```

Due replay completi in directory private nuove hanno riprodotto byte per byte gli otto PCB di stadio, compresi entrambi gli inversi, il riepilogo e i due archivi consegnati. Tempo CAD trascorso dalla prima copia alla verifica finale **0,2197 h** (13 min 11 s, 20:19:52–20:33:03 UTC del 10 dicembre 2026), inclusi i tentativi diagnostici e la riproduzione.
