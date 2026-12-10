# SECTION-MEMORY · Fuga F3 e distribuzione 1,1 V a K3

**U2.K3–L403.2 è la nuova chiusura del lotto. F3 resta sospeso per il margine di fabbricazione.** La variante F3 che conserva tutte le firme DRC lascia 249,696 µm fra il foro esportato e U2.G3 con 25 µm di scostamento sfavorevole. La variante con più spazio attorno a F3 sposta il limite sul fanout DQS0N_A. Il checkpoint adottato ha ancora 287 aperture su 189 reti e zero chiusure adottate.

| Copia | Pad collegati a L403.2 oltre al padre | Aperture | Firme DRC conservate |
| --- | --- | ---: | ---: |
| Padre C1612 + R1503 | — | 287 | 121 |
| [F3 isolato, nuovo sito](boards/f3-only.kicad_pcb) | F3 | 286 | 121 |
| [K3 isolato](boards/k3-only.kicad_pcb) | K3 | 286 | 121 |
| [Combinato della riapertura](boards/f3-k3.kicad_pcb) | F3, K3 | 285 | 121 |
| Combinato storico in revisione CAM | F3 storico, U3 storico | 285 | 121 |
| [K3 sulla copia del combinato CAM](boards/cam-plus-k3.kicad_pcb) | F3 storico, U3 storico, K3 | 284 | 121 |

Le quattro copie consegnate conservano le 921 coppie del manifest e le otto connessioni di interfaccia. Dopo refill e reload, la verifica per UUID conserva tutte le 899 partizioni originarie di pad. Il controllo storico per nome di pad ne censisce 897. Anche i componenti connessi comprendenti piste e vie conservano tutti gli oggetti sopravvissuti alla riposa dichiarata. Ogni variante USB verifica le quattro coppie del selettore, le coppie del manifest e le rispettive nuove chiusure. Tutte le copie in tabella mantengono 189 reti aperte. Le sagome, i footprint, i pad, le definizioni delle zone e le regole del progetto sono verificati rispetto al padre. [Confronti A/B per variante](evidence/outcomes.json) · [Firme del padre](evidence/parent-signatures.json)

## Presa in carico

Il BACKLOG operativo nel worktree hardware coincide byte per byte con quello di `origin/hardware` a `4a60fa86`. L'incarico MEM-F3-MARGIN-ASTRA-A assegna la riapertura a phoenix-server, branch `feature/section-memory`, al seguito della consegna `eda94c1`. I lock SECTION-MEMORY e zona-sezione-MEMORY indicano lo stesso worktree, titolare e padre `6b7bf5c6`. L'esecutore della coda era MEMORY e le altre sei sezioni server erano sospese. Le directory di lavoro e di replay sono state create vuote per questa esecuzione. Il manifest sul padre, sul feature e sul riferimento pubblicato identifica il medesimo PCB, SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. [Preflight e hash protetti](preflight.json)

Le prove sono interne a U2. Le esclusioni B5/D5, D8, G9, T9, U8/R8, N3 e W5/W8 sono proiettate su tutti gli strati. I test su A1_A toccano solo il lancio J2 locale. Il subentro server su IO/PERIPHERALS non serve a questi delta. I rami che coinvolgono U1, FLASH, U4, G9 o T9 sono classificati sotto. Il combinato storico `0bd3043f…`, il coupon F3 storico `2376c702…` e la revisione indipendente CAM sono stati verificati per hash. Le scritture riguardano le copie private e questa consegna. Una prima lettura del combinato storico dalla directory privata aveva caricato impostazioni predefinite. La prova di compatibilità è stata ripetuta caricando la scheda con il progetto e le regole del padre nella stessa directory. Il replay controlla queste impostazioni per ogni variante.

## F3 isolato

La prima prova ha rigenerato in una directory nuova il coupon storico con la sola via F3. La seconda geometria storica a griglia fine riusa il centro (27,525; 5,675) mm e dà lo stesso margine di 15,389 µm. Il nuovo confronto varia sia il centro PTH sia il raccordo. Le piste di alimentazione sono da 0,20 mm e tutte le PTH nuove da 0,45/0,20 mm.

| Prova | Foro F3 XY mm | Intervento e risultato |
| --- | --- | --- |
| `fixed` | 27,531 · 5,660 | DQS0N_A fisso. Sette marker aggiunti, con foro–rame fino a 239,2 µm fra le vie. |
| `moved` | 27,531 · 5,660 | Via DQS0N_A spostata da (27,600; 5,100) a (27,600; 5,085). Raccordo E3 ripristinato. Il conteggio resta 121 ma una firma cambia XY. |
| `robust-pads` | 27,526 · 5,657 | Con la via DQS a (27,600; 5,082), il foro F3 esportato conserva 255,095 µm verso G3 e almeno 252,731 µm verso tutti i pad estranei a 25 µm. Il foro DQS scende a 229,232 µm verso E4 nello stesso scenario. Il DRC rileva anche 247,6 µm fra il nuovo ramo In3 e la via DQ3_A. |
| `tangent` | 27,53620 · 5,67155 | DQS fisso. Il primo raccordo F.Cu lascia 249,3 µm verso il foro DQS. |
| `dogleg` | 27,53620 · 5,67155 | Cambiando il percorso F.Cu dalla sfera alla via, si recuperano le 121 firme e la continuità con una sola PTH. Il rame misura circa 0,438 mm su F.Cu e 1,933 mm su In3. |

Il taglio di E3 scollega la via DQS `4150760d-d9ef-4212-aab7-4af319719a25` dal pad `2abc0d7b-3d4e-45fb-aafd-2c31f55dd461`. Il ripristino del raccordo `76701c5e-d40c-48c8-b71d-3df0d061169c` li riunisce. Sulla prova `robust-pads` l'erosione di 25 µm misura 0,001123 mm² di perdita di riferimento sul raccordo DQS. [Oggetti prima della riposa](evidence/robust-pads-delta.json) · [Taglio](evidence/robust-pads-cut.json) · [Verifica della riposa](evidence/robust-pads-verification.json)

Per `dogleg` il foro–G3 nel CAD vale 275,169 µm. Il file metrico Excellon comanda `X27.536Y-5.672` e la distanza nominale diventa 274,696 µm. Sottraendo 25 µm rimangono **249,696 µm**, con deficit di **0,304 µm** rispetto al minimo. Verso la corona DQS rimangono 225,570 µm nello stesso scenario. L'anello radiale nominale della nuova via è 125 µm. Il budget CAD di 25 µm lascia 100 µm. Contando anche i 0,492 µm di arrotondamento vettoriale del colpo F3, il residuo sfavorevole è 99,508 µm. Nella cella F3/F4/G3/G4, la scansione dei centri Excellon a passo 1 µm, con land proprio libero e via DQS fissa, dà già un limite superiore di 274,765 µm verso i pad estranei. [Misura sul CAD e sui colpi esportati](evidence/precision.json)

L'erosione dei piani di 25 µm lascia tutte le piste originarie entro la soglia comparativa di 1 µm². Sotto G3 e F4 rimangono perdite rispettivamente di 0,000064 e 0,000014 mm². Un secondo modello trasla di 25 µm verso ciascun pad la sola area di In1 rimossa localmente. Misura 0,000059 mm² sotto G3 e 0,000013 mm² sotto F4. Queste sono proiezioni di rame e scenari di registrazione. Diametro utensile effettivo, tolleranze del fabbricante e comportamento elettrico restano da qualificare. [Delta F3](evidence/dogleg-delta.json) · [Refill, reload, USB e proiezioni](evidence/dogleg-verification.json)

## K3 e ripristino delle masse

La rimozione dei tre segmenti G3–J3 isola G3. A passo 6,25 µm F3 raggiunge 12.987 celle e nessun sito PTH con la guardia supplementare di 25 µm. Estendendo la prova alla coda J3–via si isolano sia G3 sia J3 e diventano raggiungibili 1.139 siti per F3. Entrambi i pad 1,1 V raggiungono L403.2 con una sola PTH nel campo K3. Il DRC della copia `south` mantiene 121 firme ma i due ritorni restano aperti, per un saldo complessivo di 287. La prova in ordine inverso dà lo stesso blocco. [Taglio corto](evidence/g3-cut.json) · [Taglio esteso e partizioni](evidence/g3-j3-cut.json) · [UUID e geometrie iniziali](evidence/g3-j3-before.json)

Nel primo replay K3 si conserva il tratto G3–J3. Si sostituiscono i 17 segmenti da J3 alla vecchia via, 2,490 mm in totale. Il nuovo raccordo GND su F.Cu va da (27,325; 7,400) a (27,875; 7,950) mm sul pad K4. Misura 0,778 mm a larghezza 0,20 mm ed è interamente riferito a In1 dopo il refill. G3, J3 e K4 raggiungono di nuovo U4.69. La vecchia via GND resta nel PCB. K3 a (27,200; 8,025) raggiunge il rail su In2 a (29,1625; 7,8000) con 0,401 mm su F.Cu e 2,246 mm su In2. Queste lunghezze si riferiscono al primo sito PTH, che è (27,450; 8,3125). [Delta K3](evidence/k3-delta.json) · [XY e oggetti prima di ogni aggiunta](evidence/k3-stages.json) · [Verifica K3](evidence/k3-verification.json)

Sul colpo esportato K3, il minimo foro–pad estraneo è **370,378 µm** verso K4, pari a **345,378 µm** a scostamento di 25 µm. La pista estranea più vicina è a 330,921 µm dal foro e la corona estranea più vicina a 430,146 µm. Con le corone inutilizzate rimosse, il riempimento GND su In1 è a 250,000 µm nominali. Il confronto a erosione 25 µm misura una perdita di 0,031106 mm² solo sotto il pad di alimentazione K3. La sola ritenzione delle corone interne porta il margine verso il piano a 325 µm nominali, ma a 25 µm di erosione fa perdere 0,001878 mm² sotto il ramo GND di K4, UUID `6aa45a94-8edb-42eb-8dbb-54c0d346876c`. La posa intermedia (27,4125; 8,3500) recupera il riferimento e presenta ancora 0,5 µm di arrotondamento sul centro foro. Il confronto comprende anche le zone senza riferimento sul nuovo ramo. [Misure per strato e per tipo di rame](evidence/barrel-budget.json)

**La posa K3 consegnata colloca la via a (27,412; 8,350) mm, con le corone interne mantenute.** Il centro CAD coincide con il colpo Excellon. La riposa modifica la via K3 e i due segmenti del rail che vi terminano. Il ramo definitivo misura 0,405 mm su F.Cu e 2,299 mm su In2. A 25 µm di scostamento radiale restano 100 µm di anello. Il foro esportato dista 421,841 µm da K4 e 325,500 µm dai piani GND In1/In4. I residui nello scenario a 25 µm sono rispettivamente **396,841 e 300,500 µm**. A 25 µm di erosione il solo calo di riferimento sopra 1 µm² è sotto il pad di alimentazione K3 (0,060248 mm²). Tutte le piste preesistenti, compreso il ramo K4, rientrano nella soglia. [Delta finale K3](evidence/k3-registered-land-delta.json) · [K3 isolato](evidence/k3-registered-verification.json) · [F3 nuovo e K3](evidence/k3-combined-registered-verification.json) · [Compatibilità con F3/U3 storici](evidence/k3-cam-registered-verification.json)

Con la riposa dei ritorni prima del rail, i quattro ordini/assetti rame-vie ripristinano entrambi i pad GND e chiudono K3. Forzando entrambi i ritorni a ovest, F3 e K3 raggiungono il rail ma J3 rimane isolato. Liberare la transizione CA1 apre un raccordo J3 verso massa. Ripristinando CA1 in quella posa compaiono due corti fisici GND–A1_A. Con il raccordo J3 in sede la ricerca da J2 attraversa 4.284 celle a 6,25 µm e trova zero sedi alternative, anche con la sola distanza nominale. Il ripristino separato recupera i 22 oggetti dell'isola originale CA1 e la coppia U2.J2–U1.A10. [UUID del lancio CA1](evidence/return-west-both-ca1-before.json) · [Percorsi dei ritorni](evidence/ca1.json) · [Ricerca della via CA1](evidence/ca1-sites.json) · [Corti sul PCB ricaricato](evidence/outcomes.json)

## Classificazione delle aperture del padre

Il DRC fresco identifica 80 aperture MEM e 15 aperture di interfaccia in 13 gruppi. La normalizzazione per rete e coppia di isole fisiche coincide con l'inventario già salvato. Gli estremi scelti dal ratsnest possono variare. Nella tabella la copia è il combinato della riapertura, con F3 nuovo e K3 e senza via U3. Per i gruppi di segnale le cause derivano dalle prove precedenti sul corridoio e dai confini ancora applicabili. [Inventario fresco con reti, pad, XY e UUID](evidence/parent-inventory.json) · [Studi dei gruppi e delle interfacce](../section-memory/README.md)

| Gruppo | Padre → copia | Stato nel perimetro |
| --- | ---: | --- |
| Byte A0 | 11 → 11 | Bloccato. La transizione DQ2/DQ1/DM0 presso U8001.A13/A14 entra nel fanout FLASH e nello studio precedente dava 187,311 µm foro–pad. |
| Byte A1 | 11 → 11 | Bloccato. Le 16 combinazioni DQS1± esaminate non coesistono con A1_A, DQ6_A, DQ0_A e i ritorni. La nuova prova conferma il vincolo fisico su A1_A. |
| Byte B0 | 11 → 11 | Bloccato. EMMC_D0 su In2, EXP_GPIO1 e il campo pad U8001 vincolano il fascio. La riposa locale a U2 non libera la transizione U1/FLASH. |
| Byte B1 | 11 → 11 | Bloccato dal lancio DQS1± nel settore sud, condiviso con U8001 e la finestra W5/W8. |
| Clock A | 2 → 2 | Bloccato dagli accessi accoppiati U2.J8/J9 nel campo G9. |
| Clock B | 2 → 2 | Bloccato dalla strozzatura U1.C14/C15. Nello studio precedente il ripristino lasciava nove estremità libere e 1,884 mm di scarto P/N. |
| Comando A | 7 → 7 | Bloccato dal lancio H9 in G9 e dalla condivisione del corridoio con clock A. CA1 preservato nelle copie consegnate. |
| Comando B | 8 → 8 | Bloccato da T9, U8/U10 e dal corridoio del clock B verso U1. |
| Calibrazione ZQ | 1 → 1 | Bloccata dal lancio R1503.1–U1.1D4 nel fanout U1 riservato. |
| Distribuzione 1V1 | 16 → 14 | K3 verificato dopo il ripristino delle masse. F3 verificato in CAD e sospeso per CAM. U3 verificato solo nella copia storica e nella sua copia di compatibilità con K3. Altri pad come sotto. |
| Interfaccia 1V8 | 6 → 6 | Bloccata dalle finestre G9 e T9 e dai collegamenti U1/T4/G4/U12 con POWER. |
| Feedback PMIC | 2 → 2 | Bloccato nella riserva U4/PWR tra U4.27 e R431/R432. |
| Ritorni | 7 → 7 | Bloccati i lanci U1 C3/D2, C15/A16, C24/C25/D25 e AG15. I ritorni U2 interrotti per K3 sono ripristinati. |

Sul combinato storico più K3 restano **13** aperture di distribuzione. D5 e D8 sono nelle rispettive riserve. F10 e N3 ricadono nelle esclusioni. Per F5 e F8 il taglio dei quattro segmenti GND G5/G8, nel rettangolo (28,70; 5,60)–(31,30; 6,30) mm, libera 925 e 740 celle a 6,25 µm ma zero siti PTH, anche a margine nominale. Entrambi i ritorni riacquistano l'intera isola precedente alla rimessa del rame. U5 è chiuso dalla via DQ4_B e dal ritorno T5, U8/U10 dalle finestre R8/T9. Il gruppo W5/W8 confina con Y8 e le vie DQ14_B/DQ15_B. Banco U1, U1.1D11 e U4.26 richiedono le rispettive riserve U1 e PMIC. Le ricerche a griglia documentano la finestra e il passo esplorati. [Prova G5/G8](evidence/east.json) · [Ostacoli sul combinato](evidence/front-combined.json) · [Limite ottimistico con piste estranee omesse](evidence/launches.json)

## Tempo CAD e riscontro indipendente

Il lotto ha occupato **0,771 ore trascorse** il 10 dicembre 2026, dalle 15:53:39 alle 16:39:56 UTC, dalla creazione della prima copia privata alla verifica delle quattro schede rinominate e dei replay. Il tempo include preparazione, calcolo e controlli sovrapposti sulle due copie. La fase cronometrata del secondo replay, limitata ai primi 16 casi, ha richiesto 996,82 s ed è compresa nel totale.

I 24 PCB delle due directory coincidono byte per byte. Coincidono anche gli oggetti registrati prima dei delta, le firme DRC, il numero di aperture per rete, le partizioni interrotte, le misure di ritorno e i controlli USB. Nel DRC del padre il ratsnest ha scelto estremi diversi dall'archivio per 40 marker nel primo calcolo e 43 nel secondo. Il confronto per rete e isole fisiche dà lo stesso inventario. Ricaricando le quattro schede con i rispettivi nomi di consegna, regole e librerie si ritrovano 121 firme e rispettivamente 286, 286, 285 e 284 aperture. [Replay A/B](replay-check.json) · [Reload dei file consegnati](evidence/packaged-reload.json)

## Riproduzione

Dalla radice del feature branch, con Git, KiCad CLI e Python pcbnew **10.0.7** e le librerie standard della stessa versione, eseguire il replay in una directory vuota. I file storici necessari sono estratti dal commit padre. I wrapper ARM64 possono impostare `CAD_MOUNT=/work`, `KICAD_CLI` e `KICAD_PYTHON` per mappare la stessa directory privata.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin
scratch=$(mktemp -d)
bash "$r/run.sh" "$scratch"
for n in f3-only k3-only f3-k3 cam-plus-k3; do
    cmp "$scratch/delivery/boards/$n.kicad_pcb" "$r/boards/$n.kicad_pcb"
done
```

Per esaminare le schede nel checkout, i file in `boards/` hanno progetti e regole KiCad omonimi. Nel checkout sparso il replay ricostruisce anche le librerie storiche. Le directory dei singoli esperimenti in `$scratch` contengono i DRC nativi dopo reload, le copie con selettore, i colpi Excellon e i piani di riposa. Nella consegna sono salvati i delta prima/dopo, i controlli di continuità, le differenze DRC per UUID e XY e le quattro copie distinte. [Misura della riproduzione e hash](replay-check.json)
