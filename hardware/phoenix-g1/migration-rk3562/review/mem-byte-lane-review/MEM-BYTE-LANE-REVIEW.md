# Escape LPDDR4 · byte 0 del canale B

**Per il prossimo tentativo, tenere In3** come primo corridoio da riprogettare per DQS0±. Conservare In2 come opzione mirata per singoli DQ dopo la verifica delle interferenze con FLASH e PWR. Tutte e tre le assegnazioni misurate richiedono un nuovo escape congiunto. **Zero collegamenti chiusi.**

L'analisi usa il [checkpoint adottato PHY_CFG_EXT](../../experiments/phy-power-parallel/layout-eth-cfg-ext.json), SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. KiCad 10.0.7 conferma 289 unioni aperte e 121 segnalazioni `via_dangling`. Per UUID, coordinate, descrizione e severità coincidono con il DRC archiviato del checkpoint e con quello del batch13. Sono vie passanti di 63 reti LPDDR4, 58 a U1 e 63 a U2, secondo l'inventario dei gruppi connessi. Tutte le 290 vie GND hanno rame su In1 e In4 con il centro nei rispettivi riempimenti. L'audit storico spiega come distinguere questi gruppi dal rame dei ritorni. [Audit delle 121 vie](../gnd-batch13-via-audit.md)

Ho scelto il byte 0 del canale B perché tutte le undici reti hanno una via esistente a entrambe le estremità e il precedente studio documenta già la contesa fra le due polarità DQS. Il candidato MEM integrato è uno studio locale sul batch13. Ha allargato tre tratti a 1,1 V e ha preservato le 63 aperture LPDDR4 preesistenti. Geometria e DRC delle opzioni qui sotto vengono dal PCB adottato PHY_CFG_EXT. [Candidato MEM locale U2](../../experiments/phy-power-parallel/runs/mem-u2-local-width/README.md) · [Studio DQS0_B precedente](../../experiments/phy-power-parallel/ddr-328-byte0-b-strobe-polarity-and-crossover.json)

## Terminali e lunghezze

Coordinate PCB in mm. Ogni terminale è riportato come piazzola → centro della via passante esistente (0,45/0,20 mm nominali al fronte). La lunghezza è planare fra i centri via. I valori tra parentesi indicano il totale campionato senza GND sotto la mezzeria sul riferimento assegnato. Il JSON conserva anche UUID, punti delle polilinee, lunghezze aggregate dei gruppi di rame esistenti, ritorni e ostacoli.

| Segnale | U2 · piazzola → via | U1 · piazzola → via | A · In3 | B · In2 o In3 |
| --- | --- | --- | ---: | ---: |
| DM0_B | U2.Y3 (27.200, 14.525) → (27.600, 14.200) | U1.B21 (46.500, 14.000) → (46.500, 13.850) | 18.903 (5.793) | In3 18.903 (5.793) |
| DQ0_B | U2.AA2 (26.400, 15.175) → (26.800, 14.850) | U1.B22 (47.000, 14.000) → (48.000, 15.000) | 21.201 (8.615) | In2 21.201 (8.615) |
| DQ1_B | U2.Y2 (26.400, 14.525) → (26.800, 14.200) | U1.B20 (46.000, 14.000) → (45.500, 13.500) | 18.713 (9.094) | In2 18.713 (9.094) |
| DQ2_B | U2.V2 (26.400, 13.225) → (26.800, 12.900) | U1.A20 (46.000, 13.500) → (46.100, 13.350) | 19.305 (12.562) | In2 19.305 (12.562) |
| DQ3_B | U2.U2 (26.400, 12.575) → (26.800, 12.250) | U1.C20 (46.000, 14.500) → (46.000, 14.650) | 19.349 (6.725) | In2 19.349 (6.725) |
| DQ4_B | U2.U4 (28.000, 12.575) → (28.400, 12.250) | U1.C23 (47.500, 14.500) → (47.475, 14.750) | 19.238 (7.870) | In2 19.238 (7.870) |
| DQ5_B | U2.V4 (28.000, 13.225) → (28.400, 12.900) | U1.B23 (47.500, 14.000) → (47.425, 13.750) | 19.044 (10.822) | In2 19.044 (10.822) |
| DQ6_B | U2.Y4 (28.000, 14.525) → (28.400, 14.200) | U1.C22 (47.000, 14.500) → (46.900, 14.800) | 18.510 (9.492) | In2 18.510 (9.492) |
| DQ7_B | U2.AA4 (28.000, 15.175) → (28.400, 14.850) | U1.A22 (47.000, 13.500) → (47.000, 13.350) | 18.660 (6.570) | In2 18.660 (6.570) |
| DQS0N_B | U2.V3 (27.200, 13.225) → (27.600, 12.900) | U1.1B13 (46.250, 16.100) → (46.100, 16.100) | 18.775 (8.125) | In3 24.361 (1.328) |
| DQS0P_B | U2.W3 (27.200, 13.875) → (27.600, 13.550) | U1.1A13 (46.250, 15.450) → (46.100, 15.450) | 18.597 (7.624) | In3 24.368 (1.535) |

## Opzioni sullo stesso rame

| Misura | A · Tutto In3, collegamenti diretti | B · DQ su In2, DM e DQS su In3 |
| --- | --- | --- |
| Geometria | Undici segmenti diretti. | Otto DQ e DM diretti. Per DQS0P e DQS0N, polilinee storiche a polarità fissa riprovate insieme sul checkpoint corrente. |
| Riferimento | F.Cu→In1 nei fanout esistenti, In3→In4 nei tratti sondati. | F.Cu→In1 nei fanout esistenti, DQ In2→In1, DM e DQS In3→In4. |
| Prossimità fra segnali proposti | 42 coppie sullo stesso strato entro 0,40 mm fra mezzerie. | 26 coppie sullo stesso strato, 22 su strati adiacenti entro 0,40 mm in proiezione. |
| Interferenze con rame o fori esistenti | Tutte le 11 reti, 277 riscontri rete/oggetto. | Tutte le 11 reti, 334 riscontri rete/oggetto. |
| DQS0± | Incrocio a (36,850, 14,500), con ordine P/N invertito fra le due estremità lungo Y. Lo scarto geometrico fra le due rette è 0,178 mm. | I due percorsi separati dello studio storico riutilizzano la stessa gola. La mezzeria di N è entro 0,40 mm da P per 21,407 mm. Distanza minima campionata praticamente zero, per esempio presso (30,617, 9,875). Lo scarto geometrico fra le polilinee è 0,007 mm. |
| Ritorno presso DQS | Il vuoto continuo peggiore campionato sotto N è 2,550 mm. | La deviazione riduce il vuoto continuo sotto N a 0,622 mm e quello sotto P da 1,325 a 0,848 mm. |
| Cambi di strato | Due per rete usando le 22 vie passanti esistenti. | Due per rete usando le stesse 22 vie passanti. |

I lanci DQS usano come punti di confronto le cuciture GND comuni In1/In4 più vicine per posizione. A U2, la via (29,500, 12,750) dista 1,906 mm da N e 2,062 mm da P. A U1, la via (45,500, 14,950) dista 1,297 mm da N e 0,781 mm da P. Queste distanze danno il primo vincolo di spazio per coppie di ritorno più vicine e simmetriche. Vanno verificati il rame attorno a ciascun antipad, i percorsi effettivi fino a GND e le discontinuità 3D del barilotto.

**Ostacoli prioritari.** In A il DQ0 entra nel margine del ramo `+1V1_LPDDR4` su In3 presso (29,759, 14,871) e della via a (30,200, 15,200), che resta un ostacolo di foratura anche in B. In B il DQ0 incontra inoltre `+3V3_IO` a partire da (33,255, 14,896), `EMMC_D0` presso (34,129, 14,902) ed `EXP_GPIO1` presso (34,803, 14,907). Le deviazioni DQS di B entrano nel margine delle vie del rail a (29,875, 10,600) e (33,400, 9,400). Sono coordinate del primo campione o del centro via, distinte nel JSON per oggetto. [Dati e UUID](geometry.json)

## C · Byte lane intera sul retro con settore DQS separato

Ho aggiunto una geometria comune su B.Cu, con In4 come riferimento del tronco. Le 11 reti partono dalle stesse vie passanti e includono un tratto parallelo di 6 mm fra x 34 e 40 mm. I centri DQS sono a y 11,250 e 11,650 mm. I centri DQ/DM sono distribuiti a passo 0,400 mm da y 12,450 a 15,650 mm. Con larghezza 0,200 mm, il settore DQS occupa 0,600 mm, il banco DQ/DM 3,400 mm e il gap fra i due 0,600 mm. Il totale è **4,600 mm da bordo rame a bordo rame**, pari a **5,000 mm** includendo 0,200 mm di margine esterno per lato. I raccordi laterali a questo inviluppo confluiscono dalle coordinate nella tabella dei terminali.

| Misura | C1 · ordine DQS di U2 nel tronco | C2 · ordine DQS di U1 nel tronco |
| --- | ---: | ---: |
| Lunghezza minima–massima fra via e via | 18,538–21,271 mm | 18,538–21,271 mm |
| Lunghezze DQS N / P fra via e via | 20,402 / 19,863 mm | 20,072 / 20,207 mm |
| Riscontri rete/oggetto su tutta la lane | 376 | 371 |
| Oggetti estranei distinti lungo x 34–40 mm | 79 | 79 |
| Campioni DQS senza In4 nel tronco orizzontale | 0 mm | 0 mm |
| DQ/DM senza In4 nel tronco, somma delle nove tracce | 15,975 mm | 15,975 mm |
| Inversione DQS fra raccordi sullo stesso strato | Lato U1, circa (42,317, 13,092) | Lato U2, circa (31,560, 12,127) |

Fra x 34 e 40 mm si incontrano **36 pad, 22 vie e 21 segmenti**. Il tratto DQS a y 11,250 mm passa per i pad dell'eMMC, incluso U8001.C2 a (35,250, 11,250) su EMMC_VDDI. Il banco dati raggiunge la finestra di U8001.A3 a (35,750, 12,250) e di altri pad. Compare anche il ramo D0 intorno a (35,0, 14,2), il ramo da 1,1 V a (34,0, 14,1) e la via GND a (38,0, 14,95). Le polilinee del tronco, con passo regolare, danno il margine nominale fra conduttori. Nei punti di ingresso e uscita i segmenti diagonali possono avvicinarsi alle adiacenze del tronco. Il DQ2 ha il maggiore vuoto aggregato nel tronco, pari a 3,500 mm su 6 mm.

**Riassetto minimo osservato.** La topologia di C richiede una nuova finestra B.Cu che aggiri il footprint U8001 e lasci spazio al ritorno. Uno spostamento del solo rame di D0 lascerebbe i pad nella finestra. Per mantenere la finestra fissa servirebbe invece valutare lo spostamento dell'eMMC, dei suoi collegamenti e del rail DDR. In entrambi gli ordini, quantomeno uno dei due raccordi DQS deve cambiare percorso sui lanci in cui si inverte l'ordine. Per le geometrie fissate, il grafo dei conflitti fra coppie a meno di 0,3999 mm pone un limite inferiore di **sette percorsi da ritoccare presso U2 e otto presso U1** in ciascuna variante. Il limite viene calcolato separatamente per settore e conta il più piccolo insieme di percorsi che tocca tutte le coppie in conflitto. Il conteggio indica il minimo per eliminare i conflitti rilevati fra le tracce attuali. La realizzabilità dei nuovi raccordi richiede una verifica separata. Il trasloco del tronco cambia il grafo e richiede una nuova misura.

**Esito C.** Il retro dà continuità in proiezione alle due mezzerie DQS e alla mezzeria DQ3 nel tratto parallelo. La contesa con le piazzole eMMC, il 1,1 V e il riferimento dei DQ/DM rende il trasferimento coerente meno adatto del riassetto locale In3 come prossimo tentativo. La regione B.Cu resta da rivalutare soltanto con una riserva congiunta MEM/FLASH/PWR e un nuovo corridoio. Zero chiusure.

## Riserva di alimentazione e piano di lavoro

1. **Riservare con PWR, FLASH e STACK** le vie di lancio delle 11 reti e la finestra iniziale fra x 26,35–48,45 e y 9,42–16,55 mm su F.Cu/In2/In3, con In1/In4 per ritorni e antipad. L'inviluppo include 0,45 mm oltre i centri estremi dei tratti misurati. La riserva è una proposta da riallineare prima del routing, insieme alle uscite CK e CA, al ramo DDR di L403.2 e alle risorse eMMC/IO. Rendere esplicito il conflitto In2 con `EMMC_D0`, `EXP_GPIO1` e `+3V3_IO` prima di considerare spostamenti di rame.
2. **Proteggere il rail a 1,1 V.** Conservare L403.2, il banco C1646–C1678, le vie di ritorno e i tre margini locali documentati nello studio MEM. Proteggere le sezioni F.Cu (29,240, 6,540)→(30,980, 6,600) e (30,525, 6,800)→(29,675, 7,650), e il ramo In2 (30,100, 7,400)→(30,100, 9,500). I tagli storici coinvolgono H5/H8 e R5/R8. Riservare anche accesso alle sfere isolate D5, D8, F3, F5, F8, F10, K3, N3, U3, U5, U8, U10 e all'isola W5–W8 prima di riempire il corridoio. Verificare nuovamente le isole sul padre live prima di ogni modifica.
3. **Progettare DQS0± come coppia da pad a pad** su copia privata. Cominciare su In3 lungo la deviazione con più copertura, con un nuovo ordine di uscita locale che preservi le polarità elettriche 1A13→W3 e 1B13→V3, due percorsi distinti e lo spazio per il ritorno. Dare precedenza al riassetto locale del fanout rispetto al trasferimento di una sola polarità. Valutare un trasferimento simmetrico della coppia solo con siti verificati per due vie, ritorni, geometria e compensazione dell'asimmetria. Riservare un'uscita e un corridoio congiunto per DM e gli otto DQ. Usare In2 per i DQ solo dove clearance, copertura e separazione dal rame su In3 passano insieme.
4. **Registrare ogni occupazione temporanea e il ripristino.** Salvare prima UUID, net, estremi, larghezze e strati di ciascun oggetto rimosso o riposizionato. Ripristinare esplicitamente le connessioni e i ritorni del 1,1 V, di DDR CA/CK e di FLASH/IO se una prova li sposta. Conservare identici gruppi L403.2, larghezze minime e copertura dei percorsi adiacenti, oppure ripetere la verifica elettrica e geometrica sul delta approvato. Se il ripristino fallisce o interviene un checkpoint concorrente, scartare la copia o rifare la prova sul nuovo padre verificato.

## Criteri di verifica del prossimo candidato

1. Ricaricare da disco dopo il riempimento In1/In4. Rieseguire DRC completo, controllare che le sole firme scomparse siano quelle dei terminali effettivamente connessi e che il conteggio per rete scenda per tutte le undici DQ/DM/DQS del byte. Confrontare inventario di connettività, ERC/mappa pin se toccata, le 917 coppie del checkpoint e le quattro addizionali del selettore USB sulla copia combinata.
2. Su F.Cu verificare colli, solder mask e clearance pad/pista. Su In2/In3 verificare gap DQS, isolamento DQ/DM, proiezione su piani e antipad, prossimità fra strati e angolo delle sovrapposizioni, ritorni prima e dopo riempimento e protezione delle piste esistenti. Estrarre ritardi per strato e contributi di via e package. Confermare stackup, W/S, tolleranze, rapporto di impedenza e producibilità del BGA con il fabbricante.
3. Verificare 50 Ω single-ended e 100 Ω differenziali come obiettivi preliminari, matching DQS P/N e DQ/DM–DQS, poi aggiungere CK e CA e verificare il margine di setup/hold con budget RK3562 e DRAM effettivi. I riferimenti RK3568 (ad esempio <0,305 mm fra polarità DQS) sono preliminari. Prima del via libera fisico servono prova di sequenza/rail sotto carico, training e stress memoria alle condizioni previste. [Stack e fonti RK3568/Hynix](../stack-high-speed.md) · [Piano di collaudo](../bringup-test-plan.md)

## Metodo e riproduzione

Campioni alla mezzeria distanziati ≤0,025 mm, larghezza comune 0,20 mm, margini di screening da bordo pista di 0,20 mm per rame estraneo e 0,25 mm per fori. Un riscontro indica che almeno un campione entra nell'inviluppo dell'oggetto. Le forme KiCad delle piste, pad e vie sono lette dal PCB, includendo i fori delle vie con pad interno disattivato. Per i riferimenti si leggono le zone GND salvate, includendo antipad e vuoti. Le stime non includono il conduttore di larghezza finita nella copertura della proiezione, i ritardi verticali, la continuità del percorso di corrente, la diafonia effettiva o l'impedenza. Le tre opzioni sono screening finiti su un'immagine congelata del rame. Le lunghezze fra via e via più i raccordi locali non sono misure di ritardo da die a die.

La verifica riusa DRC nativo, `pcbnew`, inventario MEM, metodo di campionamento delle zone e polilinee dello studio DQS. Il calcolo aggiunge il confronto a coordinate fisse dei gruppi di undici percorsi, con collisioni rispetto allo stato salvato e fra percorsi proposti. La seconda esecuzione con KiCad 10.0.7 ha rigenerato il JSON byte per byte. Il Python di KiCad per macOS ha emesso un avviso wxWidgets headless durante entrambe le analisi, concluse con codice zero. Eseguire dalla root del worktree.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562
r="$d/experiments/phy-power-parallel"
o="$d/review/mem-byte-lane-review"
scratch=$(mktemp -d)
"$k/MacOS/kicad-cli" pcb drc --format json -o "$scratch/drc.json" "$r/runs/eth-cfg-ext/phy-joint.kicad_pcb"
"$p" "$r/runs/mem-u2-local-width/inventory-signals.py" "$r/runs/eth-cfg-ext" "$scratch/inventory.json"
"$p" "$o/screen.py" "$scratch/inventory.json" "$scratch/drc.json" > "$scratch/geometry.json"
cmp "$scratch/geometry.json" "$o/geometry.json"
```
