# A0_A da U2.H2 a U1.B10

**Da 111 a 110 collegamenti aperti su 100 reti.** Una sola nuova via di segnale. Dal retro di U2 il percorso entra su In3 a nord di N4, affianca CKE0_B tra i fori del clock e le vie di massa e prosegue accanto ad A1_A verso U1. Il ritorno da U2.N4 ora parte dal centro della piazzola. Nessuno spostamento di componenti o fori già presenti.

## Riproduzione

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-a0-varco-clock.sh

| Input o risultato | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | e2369c9c8badd4e2714a158ea01270e97df128ac |
| layout-auto-111-f23ff991.json | 813e26fdcc43b9473dd0378ec88ea98d42b5749b9fc3ced8a39e22f92dc2539c |
| Padre cke0-finestra | f23ff9911fe69c552e18e789bc5380f71a4e1ae0418c975b1eb11b44f83d6196 |
| [Azioni in µm](actions.json) | 3b4d82252b6c48adc801fdde128759589d89135ddf4c507f400f54cb3de2ff3e |
| [PCB](phy-joint.kicad_pcb) | 768009b26d301715013b050df74ceb9309b1a6da9ee3c88b62dc914f6e4fa96c |
| [Selettore USB](selector.json) | 5b7cd75d27cab4ce3becc096080aa3c394d1636436a95b832afd354d0325a7f0 |

Il [replay](../replay-a0-varco-clock.sh) estrae padre, librerie e moduli dai commit fissati, riempie, salva e ricarica PCB e selettore. Progetto, regole e tabella delle librerie invariati. [Verifica nativa](verifica.json) di 2.008 pad, 396 → 395 gruppi con una sola fusione, 1.099 coppie ereditate e una nuova, 3.311 controlli e altre quattro coppie sul selettore. [Delta per oggetto](drc-delta.json) con zero errori e 99 avvisi residui, nessuna aggiunta o traslazione. Sul selettore coincidono le firme per tipo, severità, UUID, coordinate e molteplicità e il numero di aperture per rete.

## Via, ritorni e prove di interruzione

| Via e UUID | Centro XY mm | Contatti KiCad | Distanza da GND comune mm |
|---|---|---|---:|
| A0_A e2ee3223-07f7-47fc-bd9f-7ec56db5cfd8 | 26,800 · 7,050 | F → F e B | 1,353698 |
| A0_A e8e760e8-7d0d-46d1-9b51-54267f50433b | 40,500 · 13,500 | F → F e In3 | 1,281601 |
| A0_A b55458df-eb36-58a5-8d7c-3378fd519493 | 27,759 · 9,475 | Nuova, B e In3 | 1,044823 |

Le prime due vie risolvono i soli avvisi via_dangling scomparsi. Per entrambe restano uguali UUID, rete, XY, tipo, pila, strati, diametro 450 µm, foro 200 µm e modo di conservazione degli anelli. GetConnectedItems trova per ciascuna via sia U1.B10 sia U2.H2. GetConnectedTracks e IsConnectedOnLayer confermano i contatti diretti nelle due configurazioni.

[Percorsi e ritorni](percorso.json) con 341 cuciture comuni e tutte le 633 distanze pregresse invariate sul PCB. Ricontrollata separatamente la differenza del selettore su CC_OUT2_N. La nuova transizione usa il ritorno 2fd7295f diretto ai piani In1 e In4 verso U4.69. Il ramo GND di U2.N4 da 300 µm aumenta di 72,631 µm, arriva al centro della piazzola prima disassata di 100 µm e conserva la via b86a2b34 in comune con U2.K4.

[Tagli ereditati](inherited.json) e [controlli locali](local.json) con 2.276 prove pregresse distinte. La rimozione singola di ciascuno dei 34 segmenti aggiunti o di ciascuna delle tre vie del segnale ripristina la partizione del padre. Verificati anche i 18 segmenti riposati con lo stesso UUID e i tagli combinati su GND, A1_A, CKE0_B e alimentazioni. Sul tratto 943a174c di A1_A le estremità arrotondate delle piste contigue mantengono il contatto quando si elimina solo quel segmento, come sul padre.

## Margini misurati dopo ricarica

| Modifica | Segmenti | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|
| A0_A B | 6 | 76,2 | 120,870852 | 72,070852 |
| A0_A In3 | 28 | 76,2 | 5,163976 | 5,879588 |
| CKE0_B In3 | 7 | 76,2 | 5,163976 | 4,390050 |
| A1_A In3 | 10 | 200 | 8,977443 | 17,695188 |
| GND F | 1 | 300 | 63,574964 | 13,255390 |

[Gerber ed Excellon](margini.json) con 1.010 lavorazioni invariate e una aggiunta. [Residui minimi](cam.json) in µm sulla nuova via. Anello verso rame 61,457213, foro verso land 55,050448, fra fori 137,657213 e corona oltre i 100 µm di 25. Restano 0,499396 µm fra foro e rame dei piani oltre la regola e 3,732725 µm nella finestra M6 del clock. [2.596 sezioni](sections.json), otto riserve dei rail e [19 limiti di ritorno](budget.json) verificati. Distanza minima da G9 di 525 µm e da T9 di 104,897043 µm. Riserve di terzi e meccanica rispettate.

Su ciascuno dei piani In1 e In4 la perdita è 0,361838 mm². La sola intersezione con il rame del padre è di 11.407,258437 µm² sul tratto di massa e35fb16f riposato. Nessuna sul rame conservato. Le aperture vicine di A0_A e CKE0_A si uniscono su 3.928,872708 µm² fuori dall’antipad della nuova via, senza intersezioni con piste o pad finali. Resta un residuo di arrotondamento di 0,255649 µm² fuori dalla capsula larga 708 µm fra i due fori, inferiore a 1 µm². Tutti i tratti modificati hanno area scoperta nulla al netto dei soli antipad propri. Coincidono le [3.430 proiezioni](projection.json) native e del selettore.

A0_A misura 19,640521 mm inclusi i lanci sul fronte. A1_A passa da 18,564842 a 18,542980 mm, con crescita residua di 21,863 µm. CKE0_B passa da 25,394703 a 25,471113 mm. Svolte massime di 43,027°, 25,233° e 44,507° per eccesso sui tratti interni e sul retro dei tre segnali. Il passaggio fra CLKP_A e CLKN_A e le masse richiede ancora verifica di impedenza, diafonia e timing rispetto al clock. Restano da qualificare stub, emissioni, tolleranze CAM e montaggio.
