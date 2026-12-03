# DQ1_A · apertura del lancio frontale e ripristino dei fanout vicini

Rimuovere virtualmente la sola via DM0_A apre il collo frontale di B8. Il raccordo da 0,0762 mm può raggiungere (39,500, 12,900) mm in 1,307107 mm conservando gli altri oggetti. La stessa omissione non libera alcun centro per una via passante standard. Rimuovere la sola via DQ2_A produce 12 centri compatibili per il barilotto. La pista dalla sfera B8 non raggiunge nessuno dei 12.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La piazzola B8 resta fissa a (40,000, 14,000) mm. L'area U1 è in sola lettura. Le omissioni sono operazioni sul modello e ogni ripristino viene misurato prima di proporre un candidato. [Prova di lancio iniziale](DQ1-U1-ESCAPE.md) · [Dati e UUID](dq1-u1-fanout-restore.json)

| Fanout vicino | Sfera e centro (mm) | Pista F.Cu | Via passante e centro (mm) |
| --- | --- | --- | --- |
| DQ2_A | A8 · (40,000, 13,500) | `752d56b9-6219-4c47-8f02-097ff86854cd` | `6c246d2e-85c3-4a14-ae56-ae1fee7ca2e6` · (39,900, 13,350) |
| DM0_A | B7 · (39,500, 14,000) | `271e3ddd-dacd-4b2a-98e0-fdf7b6255e81` | `16e15de3-48a3-4595-9dc8-ee3f5b10897d` · (39,500, 13,850) |

## Omissione a oggetto singolo

| Oggetto omesso | Nodi del perimetro frontale a 1,100 mm raggiunti | Centri via ammessi su tutti gli strati esaminati | Via raggiunta dal fanout B8 |
| --- | ---: | ---: | ---: |
| Solo pista DQ2 | 0 | 0 | 0 |
| Solo via DQ2 | 0 | 12 | 0 |
| Solo pista DM0 | 0 | 0 | 0 |
| Solo via DM0 | 84 | 0 | 0 |

Il perimetro è quadrato, con distanza da B8 di 1,100 mm per lato. Altra griglia e altri margini cambiano il risultato. Il percorso dopo la sola omissione DM passa per (39,550, 13,550), (39,525, 13,500) e (39,500, 13,425) mm, con la pista DM originale conservata. La via DM deve essere ripristinata altrove prima che l'apertura abbia valore per un candidato. Con il raccordo frontale DQ1 congelato su questa uscita, il ripristino di DM non trova un sito nemmeno liberando anche il suo vecchio tratto. L'alternativa DM a (39,500, 14,150) mm manca di 0,200 mm dal margine richiesto verso C7 GND.

Con la sola via DQ2 omessa, il raccordo diretto verso il sito (39,675, 13,025) mm incontra lo stub originale di DQ2 e la piazzola A8. Le carenze sono 0,041720 e 0,081186 mm fra le geometrie considerate. Il tracciamento a più svolte non riesce a collegare nessuno dei 12 siti. Con i soli pad fissi o con i pad e la geometria di alimentazione e massa fissi la pista è capace di uscire in griglia. Il primo ostacolo indispensabile da rivedere per una pista frontale, fra i quattro oggetti provati, è quindi il barilotto DM0.

I due quadranti a Y maggiore hanno tutte e tre le piazzole estranee su passo 0,500 mm, tutte da 0,250 mm. Nel quadrato adiacente B8, tenendo il centro della via almeno 0,300 mm lontano da B8, il massimo favorevole di distanza dal centro della piazzola estranea più vicina è 0,357586 mm. Il foro standard e il margine da 0,250 mm richiedono 0,475000 mm, con un deficit almeno di 0,117414 mm in quei due quadranti. A Y minore, i quadranti hanno due soli angoli occupati dai pad considerati. Lo screening analitico del foro spiega perché non basta inserire la via nella finestra immediata a sud. La ricerca di un raccordo sul fronte verifica separatamente l'uscita verso nord.

## Apertura minima per un fanout completo

Fra tutte le sei coppie di omissioni possibili, **solo le due vie DQ2/DM0 omesse insieme** danno un lancio completo a DQ1, mantenendo entrambi i vecchi stub. Sono 12 siti compatibili. Il raccordo più corto misurato nel confronto passa da B8 (40,000, 14,000) a (39,675, 13,675), poi a una via standard in (39,675, 13,025) mm. Il rame da 0,0762 mm misura **1,109619 mm**. Lo schema richiede comunque la ricostruzione delle terminazioni DQ2 e DM0. I loro vecchi stub terminerebbero infatti in corrispondenza delle vie omesse.

| Omissione a due oggetti | Siti via ammessi | Siti DQ1 raggiunti |
| --- | ---: | ---: |
| Pista e via DQ2 | 56 | 0 |
| Entrambe le piste | 0 | 0 |
| Pista DQ2 e via DM0 | 0 | 0 |
| Via DQ2 e pista DM0 | 12 | 0 |
| Entrambe le vie | 12 | 12 |
| Pista e via DM0 | 0 | 0 |

Rilasciare anche entrambi gli stub, senza spostare pad, rail o GND, allarga a 56 i siti DQ1 raggiungibili. Con la stessa geometria fissa, i ripristini considerati separatamente offrono 208 siti con fanout per DQ2_A e 62 per DM0_A. Nessun fanout DQ1 della ricerca è compatibile con uno dei due ripristini considerati a coppie. La configurazione simultanea a tre vie resta quindi vuota nella finestra. Per il confronto sono usati sia distanza via–via, sia le due distanze via–pista opposta e la distanza fra le piste. Tutti i centri e gli stub sostitutivi provengono dalle geometrie di pad e pista reali.

| Ripristino vicino con minore carenza massima misurata | Via DQ1 esaminata (mm) | Via vicina nel confronto (mm) | Margini ancora mancanti |
| --- | --- | --- | --- |
| DQ2_A | (39,650, 12,975) | (39,900, 13,350) | 0,124306 mm via–via, 0,138100 mm fra via DQ2 e pista DQ1 |
| DM0_A | (39,725, 13,100) | (39,500, 13,850) | 0,032783 mm fra via DM0 e pista DQ1 |

Le due righe usano geometrie DQ1 diverse. Rappresentano i minimi della carenza massima fra le geometrie della ricerca, con tutte le altre distanze ricalcolate. Non si possono combinare. Il minimo puro per aprire un raccordo standard è il rilascio delle due vie. Il ripristino contemporaneo richiede un riassetto più ampio della finestra che ha fornito i siti sostitutivi provati.

## Ordine di ripristino da verificare

1. Conservare fisse le piazzole B8, A8 e B7. Tenere il barilotto DM e quello DQ2 nel perimetro di studio. Usare (39,675, 13,025) mm e il raccordo da 1,109619 mm come riferimento dell'apertura; l'uscita provvisoria non giustifica cancellazioni su CAD.
2. Cercare prima spazio alternativo per DQ2 nel confronto a tre reti. Il ripristino più favorevole ha il deficit maggiore sia fra barilotti sia verso la pista DQ1. Conservare nel modello la successiva uscita In3 e il fanout della memoria sul canale A.
3. Verificare insieme il ripristino DM0, che apre il collo frontale ma deve restare collegato a U1.B7. Qualunque spostamento del barilotto richiede adattare anche l'accesso In3 DM0 già pubblicato. Il confronto F.Cu qui non certifica tale accesso con la via spostata.
4. Approvare il lancio DQ1 solo quando i due vecchi gruppi e il nuovo fanout sono simultaneamente compatibili. Rieseguire controllo dei gruppi connessi, DRC, riempimenti, antipad e riferimento In1/In4 sullo stesso candidato. Verificare anche la produzione del collo F.Cu da 0,0762 mm.

La prova non ha generato un layout sostitutivo. Il limite è riferito a questi oggetti, alle finestre provate, ai margini e alla via passante di progetto. I pad B.Cu, i riempimenti aggiornati e la fabbricabilità richiedono un candidato completo.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dq1_u1_fanout_restore.py" > "$scratch"
cmp "$scratch" "$d/dq1-u1-fanout-restore.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
