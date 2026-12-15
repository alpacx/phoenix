# DQ8_A fra U2.B11 e U1.C2

**114 collegamenti aperti su 104 reti.** Sulla copia ricaricata, le isole dei pad con rete passano da 400 a 399. DQ8_A parte dal barile già connesso a U2.B11, corre a nord su In2, scende su B.Cu sopra U8001.P14 e cambia corridoio fra G14 e F14. Poi raggiunge il barile di U1.C2 attraverso il lato sud di U1. Rispetto allo studio storico dq8-sud resta al suo posto l'intero ritorno di U8001.A6. Il candidato aggiunge 17 segmenti e una sola via. Tutti gli oggetti precedenti sono conservati.

## Riproduzione

| Riferimento | SHA-256 o commit |
|---|---|
| origin/hardware alla lettura del README | cae5a7c231d5779d63b558728fba608b068ad39f |
| layout-auto-115-48602a6f.json | ecfbcd91b21f0f5057d11bacad78d96bcc763fbbfc97f8209586de540cbcdaad |
| cke0-a5-sud | 48602a6f99fc8b18fa03901a52a042c3eae4f6426a3820a1db522f2d674d534a |
| [Azioni in µm](actions.json) | 110da856fea9a231a5a560295b3ad43a671566d8dd62ec7d0dae5c623bd68069 |
| [PCB](phy-joint.kicad_pcb) | eb58780479da675cef9e8f4bf564bf66789f09629112fa61531d3396ac4995de |
| [Copia USB](selector.json) | 6c372aa78fed43e51a56c4b96977dc02092051f341d72f972e3a238267bab3f2 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server.

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq8-fila-g.sh

Il [replay](../replay-dq8-fila-g.sh) estrae dal registro il checkpoint indicato e gli strumenti fissati. Progetto, regole e tabella delle librerie coincidono con il padre. Il [riscontro nativo](verifica.json) su KiCad 10.0.7 copre l'identità di 2.008 pad, tutte le 1.095 coppie precedenti, la nuova coppia e 2.207 controlli locali. Quattro ulteriori coppie sul selettore USB. Il [delta DRC](drc-delta.json) mantiene 107 firme per tipo, severità, UUID, coordinate e molteplicità. Zero errori, aggiunte o traslazioni. Scompaiono solo i due via_dangling documentati sotto. Sulla copia USB coincidono con il candidato sia le firme sia le aperture per rete.

## Connessioni e ritorni

| Via DQ8_A | XY mm | Contatti KiCad prima e dopo | Cucitura comune e distanza mm |
|---|---|---|---|
| 1daba8df-5cb6-4ffe-8ac6-2f2b2395b85a | 33,200 · 3,150 | F → F e In2 | 923aac68 · 1,576587 |
| 237a2388-a57e-4648-942f-70e2c67dcb47 | 36,050 · 15,250 | F → F e B | bb71abbf · 0,580831 |
| 54f2e6b1-82ee-5907-be4e-c6a092201018 | 41,150 · 5,140 | nuova, In2 e B | 8b8e1c40 · 0,652763 |

Le prime due righe risolvono gli avvisi mantenendo UUID, rete, XY, tipo, pila, strati, diametro 450 µm e foro 200 µm. Il [controllo del percorso](percorso.json) prova i due pad, le piste direttamente connesse e IsConnectedOnLayer in entrambe le configurazioni. L'anello su F della transizione nuova è escluso dai contatti. Le 339 cuciture comuni e le 625 distanze di ritorno preesistenti restano identiche, con verifica separata della via CC_OUT2_N propria del selettore. Togliendo a turno ciascuno dei 17 segmenti, la transizione o i due barili originari, si ritrova la partizione del padre. Il replay ripete [2.071 tagli pregressi distinti](inherited.json) e [i confronti locali](local.json).

## Margini misurati

| Strato | Segmenti | Lunghezza mm | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|---:|
| In2 | 3 | 8,404801 | 76,2 | 53,798950 | 29,998950 |
| B | 14 | 15,454317 | 76,2 | 8,739050 | 9,301176 |

Il collo di bottiglia è il segmento 89459974 fra la piazzola U8001.F14 e il foro di EMMC_CLK a 41,747 · 9,499 mm. Rame a 84,939050 µm dal pad e 259,301176 µm dal foro. Deviazione massima 42,682° per eccesso. Il [budget](budget.json) conserva lunghezze e riserve di tutte le altre reti, incluse EMMC_D0 e LPDDR4_RESETN. Restano 3,732725 µm nella finestra M6 del clock. [2.487 sezioni](sections.json), otto riserve dei rail e 19 limiti espliciti di ritorno ricontrollati. Il bordo del rame dista almeno 1,7119 mm da G9 e 4,16309 mm da T9. Salvaguardate le riserve AON, RF, termiche e meccaniche.

[Gerber ed Excellon](margini.json) confermano le 1.000 lavorazioni preesistenti e una sola foratura passante aggiunta di 200 µm. [Residui della transizione](cam.json) oltre regola in µm. Restano 202,763357 verso altri fori, 215,113623 verso i land e 25 sulla corona oltre il minimo di 100. Il residuo minimo nominale di 0,499396 fra foro e rame dei piani richiede verifica CAM.

Il nuovo antipad occupa circa 0,388165 mm² per piano. La perdita interessa solo le proprie piste DQ8_A all'arrivo. Intersezione nulla con i conduttori preesistenti. Sul PCB e sul selettore risultano nulle le perdite esterne all'apertura su entrambi i piani. Le [3.289 proiezioni](projection.json) coincidono sulle due copie.

Con gli accessi su F si misurano 25,781360 mm di pista, 7,509892 mm oltre DQ9_A e 5,046996 mm oltre DQ15_A. Questi scarti geometrici richiedono verifica di timing con DQS e della byte lane completa. Restano aperti stub, impedenza, diafonia, tolleranze CAM e montaggio.
