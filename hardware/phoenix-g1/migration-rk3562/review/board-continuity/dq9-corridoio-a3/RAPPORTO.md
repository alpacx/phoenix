# DQ9_A fra U1.C1 e U2.C11

**117 collegamenti aperti su 107 reti.** Sulla copia ricaricata, le isole dei pad con rete passano da 403 a 402. Il passaggio di DQ9_A attraversa In2 e B.Cu con una transizione nuova. Il ramo di EMMC_D0 esce ora dal centro di U8001.A3. Tre tratti raddrizzati liberano spazio fra A3 e A4. DQ9_A aggira la riserva G9 a est e a sud e arriva fra i due barili originari senza spostare componenti o fori.

## Riproduzione

| Riferimento | SHA-256 o commit |
|---|---|
| origin/hardware alla lettura del README | 84765cfd158a2863232f96e6cfedc50bb4868c64 |
| layout-auto-118-5ab29125.json | 7b3f5b93c4ce119bee13d83ba2319f888b28228afefcc5d4abcef0a01c09724c |
| dm1-dq15-retro | 5ab291259fe3bd946610b12d7c0bb906f6d2b69a4002fe36f7cdedf3e42f39e7 |
| [Azioni in µm](actions.json) | b4258e5143bc973df7fa81372ba1032b0740948770df4adf4ff2f841f38e0548 |
| [PCB](phy-joint.kicad_pcb) | 645afd20b5b55cedfe4c32ffeb61aa504ec63d0e1d1c062f4ab2ed9e64cbb84b |
| [Copia USB](selector.json) | 5eb31f96516da888cfb2982f0288a64a74b80a0a9bb6da41df0f4547cfae4ea3 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server.

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq9-corridoio-a3.sh

Il [replay](../replay-dq9-corridoio-a3.sh) estrae padre, selettore, librerie, regole e strumenti dai riferimenti registrati. I file di progetto, regole e librerie coincidono con quelli del padre. Il percorso storico dq9-ovest cambiava strato fra In3 e B a 32,54 · 9,06 mm. Qui è impiegato In2 per evitare il passaggio occupato su In3. La nuova transizione è a 32,025 · 9,010 mm, con più spazio dal ramo frontale da 1,1 V.

## Connettività fisica e ritorni

[KiCad 10.0.7](verifica.json) verifica l'identità di 2.008 pad, 1.092 coppie ereditate, la nuova coppia e 2.203 controlli locali, fra cui il percorso da U8001.A3 a U1.J25 e R8001.2. La copia col selettore aggiunge quattro coppie USB. I due DRC coincidono per firme e aperture per rete. [Delta per oggetto](drc-delta.json) con 113 firme conservate per tipo, severità, UUID, coordinate e molteplicità. Nessuna aggiunta o traslazione, zero errori e due sole rimozioni via_dangling. Il replay distingue le firme DRC dalla scelta degli estremi virtuali del ratsnest e controlla tutte le isole.

| Via DQ9_A | XY mm | Contatti KiCad prima e dopo | Cucitura comune e distanza mm |
|---|---|---|---|
| 6eb3f56a-bff6-4a93-aa70-847213b7e899 | 33,200 · 3,800 | F → F e In2 | de36809b · 1,726992 |
| 120b67e2-a8ab-4e0a-825b-89b157bc26a1 | 36,150 · 14,650 | F → F e B | bb71abbf · 0,584778 |
| 5eb736ca-1c50-579f-916e-44c5bdad222b | 32,025 · 9,010 | nuova, In2 e B | b046b7a5 · 0,684270 |

Le prime due righe risolvono gli avvisi preservando UUID, XY, rete, tipo, pila, anelli Ø450 µm, foro Ø200 µm e strati. Sulle tre vie il [riscontro](percorso.json) controlla i due pad, le piste direttamente connesse e IsConnectedOnLayer in entrambe le configurazioni. L'anello esterno su F della transizione nuova non è contato come contatto. Le 339 cuciture comuni e le 624 distanze di ritorno preesistenti restano identiche. Il confronto USB include la via CC_OUT2_N specifica del selettore.

## Margini misurati

| Tratto | Segmenti | Lunghezza mm | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|---:|
| DQ9_A In2 | 5 | 8,395128 | 76,2 | 25,999684 | 25,998598 |
| DQ9_A B | 18 | 8,980164 | 76,2 | 10,061948 | 23,813742 |
| EMMC_D0 B | 3 | 1,394818 | 200 | 35,872260 | 148,706265 |

DQ9_A totalizza 18,271468 mm di pista con i due accessi su F. Deviazione massima 44,507° per eccesso. EMMC_D0 passa da 35,475580 a 35,471949 mm. Il [budget](budget.json) conserva 6,776 µm di crescita sul ramo eMMC. Resta a 3,732725 µm il residuo della finestra M6 del clock. [2.450 sezioni](sections.json), otto riserve dei rail e 19 limiti espliciti di ritorno ricontrollati. Il bordo del rame dista 35,999 µm dalla finestra G9 e 460,324 µm da T9. Salvaguardate le riserve AON, RF, termiche e meccaniche.

[Gerber ed Excellon](margini.json) confermano le 999 lavorazioni preesistenti e una sola foratura passante aggiunta, Ø200 µm. [Residui](cam.json) della transizione in µm oltre regola. Restano 234,269684 verso altri fori, 465,323780 verso i land, 158,069684 fra anello e rame estraneo, 25 oltre i 100 di anello radiale e 0,499396 fra foro e piano. Quest'ultimo margine è nominale e richiede revisione delle tolleranze CAM.

La transizione apre circa 0,388165 mm² su ciascun piano. L'intersezione della perdita con i conduttori preesistenti è nulla. Sul candidato interessa soltanto il proprio accesso DQ9_A entro l'antipad. I residui della sottrazione di poligoni fuori dall'apertura sono 0,031293 µm² su In1 e 0,029703 µm² su In4. Nessuna intersezione con pad o piste in entrambe le configurazioni. Le [3.217 proiezioni](projection.json) coincidono sul PCB e sul selettore.

## Interruzioni controllate

Rimuovendo a turno i 23 segmenti DQ9_A e la transizione si ritrova la partizione del padre. Si ripete la prova per i due barili originari. Il replay comprende i [1.931 tagli pregressi distinti](inherited.json) e [i confronti recenti](local.json), incluse le connessioni di DM1_A e DQ15_A. Su EMMC_D0 la risposta al taglio di ciascuno dei tre UUID modificati coincide con quella del padre. Togliendo il tratto corto ffcf738a, l'estremità arrotondata del penultimo tratto mantiene il contatto su A3. La sovrapposizione sale da 8,493 a 43,673 µm. Gli altri due tagli separano le stesse isole già verificate.

Rimangono da qualificare tolleranze CAM, montaggio, stub della via passante, impedenza, timing e skew della byte lane rispetto a DQS. I valori riportati sono geometrici.
