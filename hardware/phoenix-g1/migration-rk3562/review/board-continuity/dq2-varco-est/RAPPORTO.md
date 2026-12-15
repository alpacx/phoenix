# DQ2_A da U2.E2 a U1.A8 sul lato est della eMMC

**Da 113 a 112 collegamenti aperti su 102 reti.** Il passaggio avviene a ovest di U2 su In3, poi a nord su F.Cu e a est di U8001 su B.Cu. Cinque segmenti di DQ8_A si spostano verso est. Tre tratti di +1V1_LPDDR4 su In3 portano il ramo largo 600 µm a una giunzione più centrale fra le due vie. Nessuno spostamento di fori, componenti, lanci o altri oggetti. Conservati tutti gli UUID preesistenti.

## Riproduzione

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq2-varco-est.sh

| Input o risultato | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | c0a26cfde89124493a185e1075fd7015fce6c195 |
| layout-auto-113-f4b68305.json | cf81e5d6e687522037725b90930e15984f540a08c875b2a2bc2eb0c6989d1538 |
| Padre dq6-dq8-nord | f4b68305c3473d0c18445ae85cae1f9d1af2d78a5b1eb87860cfe6ff9293a58b |
| [Azioni in µm](actions.json) | 8e490ba3255dcaf34968efe5595c7037531d25536456bda9bf0884b5b4977eac |
| [PCB](phy-joint.kicad_pcb) | 6638780e0eed4cb72303179fa133407e856278a633d248b4f6b232c2c110c8cc |
| [Selettore USB](selector.json) | a8d6c1001184dffb703f9f1e46197396c7baa13e6bcd9a95839615d0b137165e |

Il [replay](../replay-dq2-varco-est.sh) estrae padre, librerie e moduli dai commit fissati, ripete il riempimento, ricarica PCB e selettore e confronta i risultati. Progetto, regole e tabella delle librerie invariati. [Verifica nativa](verifica.json) di 2.008 pad, 398 → 397 isole con una sola fusione, 1.097 coppie ereditate, una nuova e 2.209 controlli locali e di banco. Sul selettore anche quattro coppie USB. Stesso numero di aperture per rete e stesse 103 firme DRC sulle due schede. [Delta](drc-delta.json) per tipo, severità, UUID, coordinate e molteplicità, senza errori, firme aggiunte o traslate.

## Via, ritorni e prove di interruzione

| Via e UUID | Centro XY mm | Contatti KiCad | Distanza da GND comune mm |
|---|---|---|---:|
| DQ2_A 84443181-31d0-43d3-8a9a-3d81e859bf17 | 26,800 · 5,100 | F → F e In3 | 0,650000 |
| DQ2_A 6c246d2e-85c3-4a14-ae56-ae1fee7ca2e6 | 39,900 · 13,350 | F → F e B | 1,288652 |
| DQ2_A 4c919376-1f34-524c-99ee-cf2477bc03fd | 35,010 · 1,930 | Nuova, In3 e F | 1,546165 |
| DQ2_A 9047a49f-8038-5c83-b6e4-5bd38611b44f | 43,160 · 7,150 | Nuova, F e B | 1,149826 |
| GND a0d10639-d605-5064-87d2-35d04d7ee174 | 26,800 · 4,450 | Nuova, In1 e In4 verso U4.69 | — |

Le prime due vie risolvono i soli via_dangling scomparsi. Per entrambe restano uguali UUID, rete, XY, tipo, pila, strati, diametro 450 µm, foro 200 µm e modo di conservazione degli anelli. GetConnectedItems trova per ciascuna via sia U1.A8 sia U2.E2. GetConnectedTracks e IsConnectedOnLayer confermano i contatti diretti nelle due configurazioni. La nuova via presso DQ6_A ha anche un anello su B.Cu privo di pista, escluso dai contatti funzionali.

[Percorsi e ritorni](percorso.json) con otto distanze migliorate, inclusa U2.E2 da 2,608639 a 0,650000 mm, 620 immutate e 340 cuciture comuni. Controllata separatamente la differenza preesistente del selettore. [Tagli ereditati](inherited.json) e [controlli locali](local.json) con 2.165 prove pregresse distinte. Togliendo a turno ciascuno dei 18 segmenti nuovi o ciascuna delle quattro vie di segnale del percorso si ripristinano esattamente i gruppi di pad del padre. Verificati anche la rimozione indipendente della cucitura, gli otto tratti riposati e i tagli combinati sul rail.

## Margini misurati dopo ricarica

| Modifica | Segmenti | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|
| DQ2_A In3 | 4 | 76,2 | 19,678000 | 19,678336 |
| DQ2_A F | 7 | 76,2 | 65,440483 | 16,640483 |
| DQ2_A B | 7 | 76,2 | 9,524826 | 9,707598 |
| DQ8_A B | 5 | 76,2 | 9,524826 | 30,389378 |
| +1V1_LPDDR4 In3 | 3 | 600 | 19,678000 | 250,000000 |

[Gerber ed Excellon](margini.json) con 1.003 lavorazioni conservate e tre aggiunte. [Residui minimi](cam.json) in µm sulle nuove vie. Anello verso rame 109,980958, foro verso land 15,388203, fra fori 191,950154, corona oltre 100 µm pari a 25. Restano appena 0,499396 µm oltre regola fra foro e rame dei piani. La finestra M6 conserva 3,732725 µm. [2.510 sezioni](sections.json), otto riserve dei rail e [19 limiti di ritorno](budget.json) verificati. Distanza minima da G9 di 2,540324 mm e da T9 di 5,284493 mm. Riserve di terzi e meccanica rispettate.

Su ciascuno dei due piani In1 e In4 la perdita è 0,770347 mm². Nessuna perdita sul rame del padre. Le aperture vicine di DQ2_A e DQ6_A presso il bordo nord si uniscono su 5.768,146281 µm² esterni ai singoli antipad, senza alcuna proiezione di traccia o pad. Perdita esterna all'inviluppo di controllo nulla in entrambe le configurazioni. Tutti i tratti modificati hanno area scoperta nulla al netto dei soli antipad propri. Coincidono le [3.329 proiezioni](projection.json) native e del selettore.

La lunghezza totale di +1V1_LPDDR4 scende da 341,346637 a 341,210019 mm. Restano 138,655 µm di crescita disponibile sul limite ereditato. Dal punto a 25,9 · 4,9 mm alla via ovest la distanza lungo gli assi passa da 5,139022 a 4,552404 mm, alla via est da 4,539022 a 4,852404 mm. Entrambe restano connesse a L403.2 su un ramo da 600 µm. Svolta massima da 45,796° a 37,572°.

Inclusi i lanci DQ2_A misura 34,872440 mm, 10,544834 mm più di DQ6_A. DQ8_A passa da 27,300441 a 27,868554 mm. Svolte massime di 41,728° e 43,001° per eccesso. La differenza fra i bit, le transizioni, gli stub e la vicinanza delle due linee sul retro richiedono verifica di timing con DQS, impedenza e diafonia. Tolleranze CAM, montaggio, caduta sul rail e qualifica elettrica restano aperti.
