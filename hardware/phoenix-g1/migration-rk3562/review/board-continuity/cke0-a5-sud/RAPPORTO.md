# CKE0_B e A5_B sul lato sud

**115 collegamenti aperti su 105 reti.** Le isole dei pad con rete passano da 402 a 400. Sul lato sud di U2, i percorsi da U2.P4 a U1.C16 e da U2.P11 a U1.1A8 condividono il passaggio su In3. Per ottenere entrambe le connessioni ho ridisegnato insieme anche le due piste adiacenti di reset DDR ed EMMC_D0. Resta fisso l'accesso a U8001.A3 che permette a DQ9_A di attraversare la fila di piazzole sul retro.

## Riproduzione

| Riferimento | SHA-256 o commit |
|---|---|
| origin/hardware alla lettura del README | 95ed4020e2acd6a4f24477c00c8525cea259b917 |
| layout-auto-117-645afd20.json | 5d49f04573b2b38e6fbc98adf404c20c56584a202f0bd1522c0a30b13dab1345 |
| dq9-corridoio-a3 | 645afd20b5b55cedfe4c32ffeb61aa504ec63d0e1d1c062f4ab2ed9e64cbb84b |
| [Azioni in µm](actions.json) | 65fc6130caa1f9893423005eb5e451f54a0b567f5254c7700a3cff19be41e0e7 |
| [PCB](phy-joint.kicad_pcb) | 48602a6f99fc8b18fa03901a52a042c3eae4f6426a3820a1db522f2d674d534a |
| [Copia USB](selector.json) | 4cd760a973410737de8747d0464707d389a987f568bcf6f8f142f1156e38db2c |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server.

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cke0-a5-sud.sh

Il [replay](../replay-cke0-a5-sud.sh) estrae dal registro il checkpoint indicato, con il selettore, le librerie, le regole e gli strumenti fissati. Progetto, regole e tabella delle librerie coincidono con il padre. Le azioni aggiungono 44 segmenti e cambiano le estremità di 33 segmenti conservandone rete, UUID e sezione. Restano invariati componenti, forature e transizioni.

## Riscontro sulle quattro vie

[KiCad 10.0.7](verifica.json) conferma l'identità di 2.008 pad, tutte le 1.093 coppie precedenti, le due nuove e 2.204 controlli locali. La copia col selettore prova anche quattro coppie USB. Il [delta DRC](drc-delta.json) mantiene 109 firme per tipo, severità, UUID, coordinate e molteplicità. Zero errori, aggiunte o traslazioni. Scompaiono i quattro via_dangling seguenti. Il selettore coincide col candidato per firme e aperture per rete.

| Via | Pin presso la via | XY mm | Cucitura comune e distanza mm |
|---|---|---|---|
| 273fe446-3ea5-456e-a9f7-64675513c199 | U2.P4 | 28,400 · 10,300 | 63eed0b1 · 1,023035 |
| 6a758a7f-7d5f-4dce-bf57-46643248886b | U1.C16 | 44,000 · 14,650 | 2a5445b9 · 0,770146 |
| 736bec16-71a4-4511-86a9-543f628ee8bc | U2.P11 | 33,200 · 10,300 | b046b7a5 · 1,105102 |
| 3301f0c1-a55c-40a2-b9ea-ee417f7a264e | U1.1A8 | 42,850 · 15,450 | 0509a018 · 0,610328 |

Per ogni riga coincidono UUID, XY, rete, tipo, pila, strati, diametro 450 µm e foro 200 µm. Il contatto prima limitato a F raggiunge ora entrambi i pad della coppia su F e In3. Si verificano direttamente le piste e IsConnectedOnLayer in entrambe le configurazioni. [Percorsi ordinati e distanze](percorso.json) comprendono tutti gli accessi. Le 339 cuciture comuni e le 625 distanze di ritorno preesistenti restano identiche, fatte salve le differenze già proprie del selettore su CC_OUT2_N nel confronto fra configurazioni.

## Margini misurati

| Rete | Tratti modificati su In3 | Larghezza µm | Lunghezza totale prima → dopo mm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|---:|
| CKE0_B | 26 | 76,2 | 0,665388 → 25,394703 | 10,958574 | 10,999994 |
| A5_B | 18 | 76,2 | 0,665388 → 17,787214 | 10,957414 | 11,018648 |
| LPDDR4_RESETN | 17 | 200 | 16,453724 → 16,659209 | 10,957414 | 14,394147 |
| EMMC_D0 | 16 | 200 | 35,471949 → 35,422059 | 10,989386 | 14,423328 |

La nuova deviazione massima è 44,507° per eccesso. Il reset si allunga di 205,485 µm. La variazione di EMMC_D0 recupera 49,890 µm e lascia 56,666 µm di crescita nel [budget](budget.json). Restano 3,732725 µm nella finestra M6 del clock. [2.485 sezioni](sections.json), otto riserve dei rail e 19 limiti espliciti di ritorno ricontrollati. Il bordo del rame dista almeno 823,856 µm dalla finestra G9 e 104,897 µm da T9. Salvaguardate le riserve AON, RF, termiche e meccaniche.

[Controllo Gerber ed Excellon](margini.json) sui 77 tratti. Differenza di riempimento nulla su In1 e In4. Nessuna perdita di riferimento fuori dalle aperture terminali. Le [3.272 proiezioni](projection.json) coincidono sul PCB e sul selettore.

## Indipendenza dei collegamenti

Le interruzioni su ciascun percorso separano i pad interessati lasciando l'altro collegamento integro. I tagli combinati ricostruiscono le isole del padre. Verifiche ripetute separatamente su ciascuna delle quattro vie. Il replay riprova [2.013 tagli pregressi distinti](inherited.json) e [i confronti locali](local.json). I 33 UUID modificati di reset ed EMMC_D0 mantengono la risposta al taglio del padre.

Restano da qualificare tolleranze CAM, impedenza, diafonia, timing e skew del canale B e del reset. I margini sono geometrici.
