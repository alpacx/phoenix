# DQ11_B tra U2.U11 e U1.B26

La coppia chiude un'apertura. Restano **91 collegamenti su 85 reti**. La copia contiene 70 avvisi e zero errori DRC. Il montaggio e la qualificazione elettrica restano aperti.

## Padre e riproduzione

Il README nel registro origin/hardware adotta `layout-auto-92-fe8e321e.json` al commit `a8c97a8c0106081d7751c7c20c6471a60ee7543a`. SHA-256 del manifest `68b249eb4b0713ef6ad0f25cf98bb107dc6ca7f2d65d04b606f8f9542e2c4ce5`, PCB `fe8e321ea5a1bd84206d71d325cb0ad5c6c4bf9f869e1e27a9473c426adc56c5`.

Il PCB [candidato](phy-joint.kicad_pcb) ha SHA-256 `ca074814c86a975451376f6200d6863c66a3bfc0764e583bf2c43d9a9fd762f4`. Con TMPDIR impostata, dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq11b-arco-u11.sh`. Se il registro è esterno al worktree impostare PHOENIX_REGISTRY sul repository locale con i commit storici. Il replay parte dal padre, ricostruisce il PCB e il selettore, riempie i piani e verifica gli esiti ricaricati con KiCad 10.0.7. [Azioni](actions.json) e [percorso](route.json) contengono le coordinate, gli UUID e l'ordine degli interventi.

## Percorso elettrico

La pista da 76,2 µm parte su In2, sale a est della riserva G9, passa sul fronte a nord di DQ2_A e torna su In3 a est di DQ15_B. I tre tratti contano 20, 21 e 12 segmenti. I due nuovi fori passanti hanno piazzola da 450 µm, foro da 200 µm e anelli sui soli strati collegati. Le vie finali restano dove erano. La lunghezza complessiva sul rame è 44,038712 mm, esclusi i barilotti. Svolta massima sul percorso 44,379°. La lunghezza non qualifica lo skew LPDDR4. Restano da validare stackup, impedenza, tempi e integrità del segnale.

Le sole firme DRC scomparse sono le due `via_dangling` in tabella. [Delta per oggetto](drc-delta.json) e [verifica](verifica.json) confrontano UUID, classe, posizione, molteplicità, rete, barilotto e anelli. KiCad vede entrambi i pad U2.U11 e U1.B26 su ciascuna via nel PCB e con il selettore. La rimozione di ogni via e di ogni singolo segmento riapre la coppia.

| Via | Coordinate in mm | Contatti prima | Contatti dopo | GND comune in mm |
|---|---|---|---|---|
| 6a70c9c3-8192-4373-983d-2a90bfb08de3 | 33,200 · 12,250 | F | F e In2 | 0,945053 |
| d99820f0-d858-43bd-9b83-d93bbc1794fc | 48,750 · 13,050 | F | F e In3 | 0,845468 |

I nuovi cambi a (37,382 · 4,396) e (51,660 · 6,737) mm hanno ritorni distanti 0,576923 e 0,585437 mm con limite 1,80 mm. I 349 ritorni comuni a In1 e In4 sono conservati. Nessun peggioramento per le 661 vie non di massa del padre. Il riferimento è In1 per F e In2, In4 per In3 e B. Nessuna nuova area scoperta fuori dagli antipad propri sulle 4.441 proiezioni confrontate. [Proiezioni](projection.json), [ritorni](return.json) e [controlli dimensionali](guard.json) includono le verifiche di TX1, delle riserve e dei piani.

La via di alimentazione eMMC 83b571a0 si sposta a (36,532 · 4,220) mm e conserva F, In3 e B, con anelli sui soli strati attivi. La T sul tronco da 500 µm è a monte della nuova curva. Tagliando l'insieme dei due tratti si ottiene la stessa partizione del padre. Il taglio isolato a valle equivale a interrompere la via 02a73002 oppure la pista 4db859fd. La via di massa e0e39aa3 si sposta a (49,118 · 11,073) mm. Invariati componenti, piazzole, larghezze preesistenti, progetto, librerie e regole.

## Margini misurati

| Grandezza | Residuo in µm |
|---|---:|
| Pista verso altro rame | 1,025949 |
| Pista verso foro | 2,384886 |
| Foro Excellon verso rame, piani inclusi | 0,499396 |
| Foro verso land | 20,404318 |
| Foro verso altro foro | 126,922872 |
| Anello verso altro rame | 50,722872 |
| Anello oltre 100 µm | 25 |
| Finestra clock eMMC M6 | 3,732725 |
| Riserve U2.G9 e U2.T9 | 11,481446 e 411,900 |
| Foro nord e bordo nord | 111,420056 e 649,900 |
| Lunghezza DQ15_B sotto 31,5 mm | 1,751 |
| Crescita residua EMMC_IO_1V8 e +3V3_IO | 301,086 e 703,478 |

DQ9_A si accorcia di 96,001 µm. Il ramo da 3,3 V mantiene 500 µm e si accorcia di 59,752 µm. EMMC_IO_1V8 cresce di 53,337 µm. I margini sono geometrici sul progetto e sugli output Gerber ed Excellon. Le distanze residue minime richiedono revisione CAM prima di qualsiasi valutazione produttiva.

## Continuità

I 2.008 pad passano da 377 a 376 gruppi con la sola fusione dichiarata. Verificate le 1.118 coppie del padre e la nuova coppia, 3.380 controlli totali e 4.634 [sezioni di rame](sections.json). [Tagli](local.json) e [storico](inherited.json) verificano 3.652 insiemi distinti di tagli ereditati, le interruzioni sui 22 oggetti modificati e quelle su DQ11_B. La [variante USB](selector.json) conserva i quattro controlli e le firme del candidato. La [verifica dei recuperi](continuita.json) conferma CS0 e 12 delle 14 coppie dq5-dm. U1.B1–U2.E11 e U1.B2–U2.F11 rimangono aperte nella zona riservata.
