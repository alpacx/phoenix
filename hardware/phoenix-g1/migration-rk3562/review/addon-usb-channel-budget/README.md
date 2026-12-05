# ADDON-USB-CHANNEL-BUDGET

Studio in sola lettura completato sul checkpoint LCSC. **F.Cu con ritorno In1 è la topologia da riesaminare dopo aver liberato il fanout di U1.AE26.** Il rame fisso e le regole correnti impediscono di portare entrambe le polarità a J3. Il budget elettrico sotto vale per un percorso futuro con ritorni continui e lancio caratterizzato.

## Base e verifiche

- Prenotazione `phoenix-server`, ramo `feature/addon-usb-channel-budget`, padre `894c18d8f564467b051d0bc762b7298cd8536c6a`; riga e lock di lotto coerenti, registro locale `hardware` allineato al riferimento locale `origin/hardware`. L'autorizzazione copre lo studio nella finestra x49–72, y0–27 mm a geometria fissa.
- Manifest LCSC con SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. Il PCB del manifest, SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, coincide con quello al commit padre. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)
- Replay in copia privata con KiCad 10.0.7. Identiche 121 firme `via_dangling` per tipo, severità, UUID e coordinate. Restano 289 unioni minime aperte su 189 reti, con identici conteggi per rete. Il DRC Linux ha scelto 77 estremi alternativi nell'inventario complessivo delle aperture, mentre le firme delle due aperture del lotto coincidono. Replay del selettore con 917 coppie del layout e 4 proprie, nessuna nuova violazione. **0 chiusure CAD.** [Evidenza geometrica e DRC](geometry.json)

| Polarità | U1, mm | J3, mm | Minimo geometrico |
| --- | --- | --- | ---: |
| DP | AE27 (49,500; 25,500) | 19 (67,300; 1,145) | 30,166 mm |
| DM | AE26 (49,000; 25,500) | 21 (67,700; 1,145) | 30,706 mm |

## Ipotesi a geometria fissa

- **F.Cu e In1.** Sia la diagonale diretta sia il detour a est conservano aperture del riferimento sotto gli assi campionati. Il detour a est misura 32,857/33,331 mm per DP/DM e manca il piano in 64/57 campioni a passo ≤25 µm. Il vincolo decisivo è precedente: gli otto land circolari da 0,25 mm intorno ad AE26 formano un anello a passo 0,50 mm. Con clearance U1 di 0,0762 mm, qualsiasi passaggio fra due land lungo l'anello richiede W ≤0,0976 mm. Un centro pista da 0,20 mm non può attraversare l'anello perché le due zone di esclusione dei land adiacenti si sovrappongono lungo ogni lato. Anche AE27 è rame estraneo rispetto a DM.
- **F.Cu–In2–F.Cu e F.Cu–In3–F.Cu.** I dogbone esterni proposti riusano lo stesso fanout frontale impossibile. Una PTH minima da 0,45/0,20 mm non offre una via d'uscita senza interessare il land AE26. Sulla circonferenza di raggio 0,125 mm intorno ad AE26, il centro della PTH è sempre entro 0,421 mm da almeno un land cardinale, a fronte di 0,4262 mm richiesti. Quella circonferenza è quindi una barriera al centro della PTH; una PTH dentro la barriera centra il foro sul land o lo interseca. Il via-in-pad è una geometria fuori dalla posa fissa di questo lotto. Nel tratto interno i campioni senza In1 sono 25/56 e quelli senza In4 161/191 sull'intera spezzata inclusi i lanci. In2 usa soprattutto In1 e In3 soprattutto In4. Entrambi richiedono anche il secondo piano e il controllo del rame sullo strato di segnale opposto.
- **J3.19/21.** Il passo di 0,40 mm con land da 0,23 mm e clearance da 0,17 mm limita una pista centrata a W ≤0,23 mm nella fila, prima di considerare gli altri ostacoli. Per una PTH da 0,45 mm centrata il margine rame verso il land adiacente scende a 0,060 mm e gli anelli della coppia si sovrappongono di 0,050 mm. Un cambio strato richiederebbe via distanziate dopo un breakout frontale. La via GND esistente più vicina ai due contatti è a 0,927/1,086 mm dai centri di 19/21, utile come riscontro geometrico per la futura estrazione del ritorno. Il valore della capacità va riferito all'accoppiamento completo DF40C/DF40HC, inclusi i land e il ritorno della figlia. [Progetto espansione](../../experiments/stacked-expansion/README.md)

Le spezzate sono proiezioni di confronto nel dominio assegnato. Lunghezze e campioni del piano servono a dimensionare le ipotesi e non attestano un percorso DRC percorribile. Per il caso esterno 7628 serve un collo a J3. Il 3313 rimane più compatto nel tratto controllato, ma la sua geometria nominale è sotto la larghezza minima attuale di 0,20 mm e sotto il gap predefinito di 0,20 mm. Anche la coppia 3313 F.Cu da 0,20/0,25 mm ha margine ridotto, con 81,84 Ω nominali nel modello locale.

## Geometrie, ritardo e skew

W e S sono larghezza e gap tra bordi. I valori per 90 Ω derivano dall'interpolazione lineare dei punti FEM locali per coppie uniformi; per 3313 interno si estrapolano circa 3 µm. Il ritardo usa la permittività effettiva di modo dispari delle stesse sezioni. Su strato interno si includono i due lanci F.Cu e il percorso verticale utile delle due PTH. Il ritardo di tabella esclude carichi concentrati e package. [Stackup e modello locale](../stack-high-speed.md) · [Dati e calcolo](budget.json)

| Stack | Strato | W/S per ≈90 Ω (mm) | ps/mm | Ritardo DP / DM (ps) | Skew grezzo (ps) |
| --- | --- | --- | ---: | ---: | ---: |
| 3313 | F.Cu | 0,117/0,117 | 5,78 | 190 / 193 | 2,74 |
| 3313 | In2 | 0,343/0,250 | 7,03 | 232 / 236 | 3,60 |
| 3313 | In3 | 0,343/0,250 | 7,03 | 234 / 238 | 3,60 |
| 7628 | F.Cu | 0,309/0,250 | 5,84 | 192 / 195 | 2,77 |
| 7628 | In2 | 0,300/0,250 | 7,09 | 234 / 237 | 3,62 |
| 7628 | In3 | 0,300/0,250 | 7,09 | 237 / 240 | 3,62 |

## Confini pass/fail e budget della figlia

La guida locale **USB 2.0** RK3568 §1.1, tabella 1, dà 90 Ω differenziali, traccia su carrier <152,4 mm, skew geometrico <0,508 mm e raccomanda <4 vie, con massimo assoluto 6. Per ripartire il budget, applichiamo cautelativamente gli stessi vincoli alla somma carrier + figlia, contando le vie per conduttore. L'obiettivo 81–99 Ω del progetto è un intervallo di screening trasposto alla sezione uniforme. Le soglie sono riferimenti di progetto in attesa di dati RK3562 e del connettore reale. [Guida Rockchip, p. 13](../../../reference/Rockchip_RK3568_High_Speed_PCB_Design_Guide_V10_EN_2021-4-12.pdf)

Usare simultaneamente i seguenti criteri.

1. **Lunghezza.** Il conduttore più lungo deve rimanere sotto 152,4 mm cumulati. Il modello riserva anche la lunghezza di compensazione dello skew senza darle credito sulla gamba corta. Per F.Cu restano **<118,59 mm** sulla figlia. Le ipotesi interne lascerebbero <119,27 mm prima degli altri gate.
2. **Skew.** Il target illustrativo lato base è ≤0,10 mm equivalenti dopo tuning. Alla figlia restano <0,408 mm per lo skew geometrico cumulato in caso sfavorevole. Per lo screening temporale si converte l'intero limite di 0,508 mm con la velocità della sezione più rapida della base (2,94–2,97 ps di budget); si imputano poi 0,10 pF di sbilanciamento a J3 (2,25 ps al primo ordine) e 1 ps di sbilanciamento per transizione come ipotesi. F.Cu usa 2,83 ps e lascia **circa 0,11–0,13 ps** alla figlia in questo scenario conservativo. Con due transizioni le ipotesi interne superano il budget temporale assunto. Occorre usare il ritardo reale per strato e lo sbilanciamento estratto dei lanci per ripartire i ps sul canale fisico.
3. **Transizioni e capacità del lancio.** Si usa un limite di studio `|Sdd11| ≤ 0,20` (return loss ≥14 dB) fino a 1 GHz, banda indicativa per i fronti HS e non soglia USB-IF. A ogni discontinuità si attribuisce un costo `atanh(|Γ|)`; la somma ≤`atanh(0,20)` limita la riflessione della cascata nel caso di fase sfavorevole per i due-porte reciproci e lossless del modello. Una sezione uniforme con impedenza 81–99 Ω consuma fino a due interfacce da 90 Ω. Ogni PTH usa un termine serie di 0,6 nH differenziali e uno shunt di 0,20 pF per linea oltre allo stub aperto; per il termine di stub si assume 90 Ω differenziale e si usa `tan(ω·t_stub)`. La capacità di J3 è uno shunt simmetrico riportato a ciascuna linea, con costo `asinh(ω·45·C/2)`. Alla figlia si attribuisce il costo del proprio `|Sdd11|` complessivo. [Modello riproducibile](budget.py)

| Caso con estremi di impedenza | Via per linea | C max J3 per linea con figlia adattata |
| --- | ---: | ---: |
| F.Cu | 0 | 0,690 pF |
| Una transizione PTH, sensibilità | 1 | 0,204–0,341 pF secondo lo stub |
| F.Cu–In2/3–F.Cu | 2 | Nessun margine, anche a 0 pF |
| Tre o più transizioni | ≥3 | Nessun margine |

Una sola transizione è un punto di sensibilità, perché entrambi i pad terminali sono SMD su F.Cu. Con una sezione uniforme esattamente a 90 Ω, due transizioni ammettono **0,465–0,484 pF** su In2 e **0,521–0,533 pF** su In3. In3 risparmia stub (4,62–4,88 ps contro 5,73–6,14 ps su In2), ma ha una corsa verticale maggiore e usa soprattutto il riferimento In4, con più interruzioni sulle proiezioni provate.

Sul caso esterno, se J3 occupa 0,50 pF per linea, alla figlia restano **`|Sdd11| ≤0,027`** (circa 31,4 dB di return loss nel modello). Viceversa, se alla figlia si riserva 0,05, J3 deve stare entro **0,335 pF**. Il limite Rockchip lascerebbe fino a 3 via raccomandate o 6 assolute sulla figlia in questo caso, sempre soggette al residuo di riflessione. Asimmetria del ritorno, discontinuità aggiuntive, diafonia, perdite e tolleranze di fabbricazione richiedono estrazione o misura. Il modello a sezione uniforme non attribuisce margine a un riferimento interrotto o ai colli di lancio. La qualifica del canale richiede TDR e/o parametri S del DF40 accoppiato con figlia, oltre alla prova USB HS.

## Riproduzione

Dalla radice del repository, predisporre una copia privata con la stessa struttura di directory. Servono il checkpoint LCSC con i sidecar, il PCB e il manifest `layout-pmic-image-c468.json`, `experiments/usb-current-selector`, `hardware/phoenix-g1/tools` e le librerie locali indicate dalle tabelle dei footprint. Nella copia della tabella del selettore ricondurre i vecchi prefissi assoluti alla copia privata. Usare KiCad 10.0.7 e un Python con `pcbnew`.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
L="$E/phy-power-parallel"
R="$E/../review/addon-usb-channel-budget"
M="$L/layout-eth-cfg-ext-lcsc.json"
kicad-cli pcb drc --format json -o fresh.json "$L/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
python3 -B "$E/usb-current-selector/verify_layout_delta.py" "$M" --output usb-replay.json
python3 -B "$R/geometry.py" "$M" fresh.json usb-replay.json > geometry-replay.json
cmp geometry-replay.json "$R/geometry.json"
python3 -B "$R/budget.py" > budget-replay.json
cmp budget-replay.json "$R/budget.json"
```
