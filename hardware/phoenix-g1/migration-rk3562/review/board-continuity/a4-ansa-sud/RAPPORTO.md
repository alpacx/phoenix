# A4_B da U2.R11 a U1.1A9

**Da 110 a 109 collegamenti aperti su 99 reti.** Un solo nuovo collegamento. A4_B passa a est di T9 e poi a sud di EXP_GPIO2 insieme a CKE0_B, A5_B, RESETN ed EMMC_D0. Ho spostato la via di EXP_GPIO2 dal lato sud al lato nord del fascio, recuperato la lunghezza sul percorso fino a J3 e adattato le alimentazioni e i ritorni interessati. Nessun componente spostato.

## Riproduzione

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-a4-ansa-sud.sh

| Input o risultato | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 1f8f25072ac4196305bfd8815480c7294575810d |
| layout-auto-110-768009b2.json | 161e80ca2df05e11cce60a3d3a50603b397495091f2a6527ad6a6e8ed48a8045 |
| Padre a0-varco-clock | 768009b26d301715013b050df74ceb9309b1a6da9ee3c88b62dc914f6e4fa96c |
| [Azioni in µm](actions.json) | c92846e7cac40a42e4ac473e7fdaab61d3f8c6aae43bd8568a28ceb4ce4ebed4 |
| [PCB](phy-joint.kicad_pcb) | 074913943df1e7b23d6dd740233b182708051cfad8747e38b7b10206b66eca3c |
| [Selettore USB](selector.json) | c098fb385e18b1f5c79fbdbc097703dc02cc8d0e9b7215cab63cac474d5fbac3 |

Il [replay](../replay-a4-ansa-sud.sh) estrae padre, librerie e moduli ai commit fissati, riempie, salva e ricarica PCB e selettore con KiCad 10.0.7. Progetto, regole, librerie e associazione dei 2.008 pad invariati. [Verifica nativa](verifica.json) da 395 a 394 gruppi di pad con rete, escluse fusioni aggiuntive, 1.100 coppie ereditate, una nuova, 3.313 controlli e altre quattro coppie sul selettore. Il [delta DRC](drc-delta.json) ha zero errori e 97 via_dangling residui, nessuna aggiunta o traslazione. Sul selettore coincidono tipo, severità, UUID, coordinate, molteplicità e numero di aperture per rete.

## Connessione e ritorni

| Via e UUID | Centro XY mm | Contatti KiCad | Distanza da GND comune mm |
|---|---|---|---:|
| A4_B 6c53e1f0-e35e-4e89-b97b-c739e9a87479 | 33,200 · 10,950 | F → F e In3 | 1,043132 |
| A4_B bac6f921-91c9-462e-9214-56d8f5bf4eba | 43,500 · 15,450 | F → F e In3 | 1,118034 |

Sono i soli due avvisi risolti. Per entrambe le vie restano identici UUID, rete, XY, tipo, pila, strati, diametro 450 µm, foro 200 µm e modo di conservazione degli anelli. GetConnectedItems trova per ciascuna via sia U2.R11 sia U1.1A9. GetConnectedTracks e IsConnectedOnLayer confermano i contatti diretti nelle due configurazioni. I 23 segmenti su In3 sono larghi 76,2 µm, con svolta massima di 31,371° e tratto minimo di 170,516 µm. Ogni singola interruzione e la rimozione di ciascuna via ripristinano la partizione del padre.

Conservati i [tagli ereditati](inherited.json) e i [controlli locali](local.json), con 2.318 interruzioni pregresse distinte e 130 oggetti preesistenti ritestati singolarmente. Verificate anche le cinque serie allungate, le interruzioni di gruppo, le prove PHY e le cuciture indipendenti. Da 12.497 a 12.527 oggetti di rame instradato. Aggiunti i 23 tratti di A4_B, tre raccordi per EXP_GPIO1, due per LCD_SCLK e due per VCCA_1V8. Nessun UUID rimosso.

[Percorsi e ritorni](percorso.json) con 341 vie GND comuni ai piani In1 e In4, 627 distanze invariate e sette migliorate sul PCB. Ricontrollati anche i 19 limiti specifici, la differenza del selettore su CC_OUT2_N e il pad GND aggiuntivo R1105.1 presente sul selettore prima e dopo.

| Via | Centro iniziale mm | Centro finale mm | Ritorno prima → dopo mm |
|---|---|---|---|
| EXP_GPIO2 51b5157b | 37,977 · 17,321 | 37,975 · 16,576 | 1,171209 → 1,144684 |
| EXP_GPIO0 4ec7bfb5 | 35,780 · 15,852 | 35,757 · 15,834 | 0,994807 → 0,973318 |
| EXP_GPIO3 37e99e82 | 35,785 · 16,642 | 35,741 · 16,610 | 1,778729 → 1,743005 |
| LCD_CS_N f22be0fe | 37,830 · 19,010 | 37,810 · 19,106 | 0,656868 → 0,651161 |
| LCD_SCLK 223282e4 | 37,865 · 19,665 | 37,940 · 19,805 | 0,655477 → 0,654664 |
| GND 2fb9b84a | 38,204 · 18,470 | 38,157 · 18,555 | VCCA_1V8 0,804808 → 0,769708 |
| GND dcb7d9da | 38,140 · 20,260 | 38,284 · 20,362 | LCD_MOSI 0,657419 → 0,653070 |

Nessuna delle vie spostate appartiene alle firme di avviso. Il foro di GND d522eecc a 34,150 · 17,500 mm rimane da 300 µm con diametro nominale di 600 µm. Privi di contatti, i soli anelli interni In2 e In3 sono omessi. Restano F, In1, In4 e B, con conduzione effettiva invariata su In1, In4 e B verso C1603.2, C1604.2 e U4.69. Il replay confronta geometria, strati attivi e gruppi completi di pad delle otto vie. Sette fori spostati, 1.004 invariati, nessuno aggiunto o soppresso.

## Lunghezze e passaggi

Somme degli assi di rame per rete in mm, senza barili. Il [bilancio](budget.json) applica le crescite residue ereditate alle lunghezze misurate sul padre. Il trattino indica che per la rete manca un tetto numerico in quel bilancio.

| Rete | Prima mm | Dopo mm | Crescita residua µm |
|---|---:|---:|---:|
| A4_B | 0,665388 | 16,389564 | — |
| A5_B | 17,787214 | 17,736613 | — |
| CKE0_B | 25,471113 | 25,429655 | — |
| RESETN | 16,659209 | 16,827917 | — |
| EMMC_D0 | 35,422059 | 35,461960 | 16,765 |
| VDD_CPU | 106,701837 | 106,500879 | 1.752,098 |
| VDD_GPU | 54,639015 | 54,951676 | — |
| VCCA_1V8 | 48,029669 | 48,060143 | 635,823 |
| GND | 667,817555 | 667,742034 | 183,980 |
| EXP_GPIO0 | 70,226863 | 68,646011 | 1.587,409 |
| EXP_GPIO1 | 105,016103 | 104,871289 | 1.373,688 |
| EXP_GPIO2 | 52,697068 | 52,689297 | 37,034 |
| EXP_GPIO3 | 46,698905 | 46,665513 | 134,996 |
| LCD_CS_N | 33,997217 | 34,044402 | — |
| LCD_SCLK | 18,652284 | 18,921743 | — |

Conservate tutte le larghezze preesistenti. Sui tratti fino a 150 µm crescono EXP_GPIO0 di 201,728 µm, EXP_GPIO2 di 399,436 µm ed EXP_GPIO3 di 17,017 µm, mentre EXP_GPIO1 si accorcia di 144,814 µm. Rimane la curva preesistente presso J3. LCD_SCLK parte da U1.N3 con un nuovo raccordo da 242 µm, poi riprende a 200 µm. Su In3 il nuovo raccordo parte sull'asse del tratto d0850378 mantenuto. Il clock eMMC a U8001.M6 resta invariato, con margine locale di 3,732725 µm.

Su VDD_GPU i due estremi prima separati di 380,501 µm fra bff434b3 e d71ca58b ora coincidono. A fronte di 0,782 quadrati geometrici in più, il tratto da 400 µm supera la prova continua da 398 µm. VDD_CPU mantiene 448 µm continui sul ramo da 450 µm, VCCA_1V8 passa a 298 µm sul retro fino a C1644.1 e a 198 µm sul fronte. Verificati anche 498 µm su GND verso C1608.2 e 198 µm fra la via dcb7d9da e le sfere U1.1H1 e U1.1J1. [2.747 prove di sezione](sections.json), comprese le 2.596 precedenti con 94 gruppi o estremi interessati.

## Piani e margini residui

Le [3.484 proiezioni](projection.json) native e del selettore coincidono. [Rame e riferimenti](margini.json) dei 152 tratti modificati o nuovi con zero area scoperta oltre le proprie aperture. Sui piani In1 e In4 la perdita geometrica è rispettivamente 0,550537 e 0,550536 mm², il recupero 0,565720 mm² su ciascuno. L'intersezione della perdita locale sotto U1.M3 è interamente nell'apertura della via LCD_CS_N sulla stessa rete. Anche le aperture dei raccordi di EXP_GPIO2, EXP_GPIO3 e LCD_CS_N appartengono alla rispettiva rete.

Nel [controllo dei contorni](percorso.json) il riempimento di In1 cambia l'arrotondamento dei vertici su un lato dell'apertura di VDD_NPU 5a65c0e8, con scarto massimo di 0,439 nm rispetto alla faccia ideale e perdita apparente fino a 0,017002 µm². Tutte le differenze restano entro la medesima apertura. Sulla pista USB_TX1_N 95abe245 l'intersezione booleana grezza è 0,000346 µm². Il ritaglio diretto non trova alcuna nuova zona scoperta. Ricomponendo i contorni In4 le due aree sono 53.615,652065 e 53.615,625903 µm², entro l'apertura propria invariata di 93c6bc30. I due vertici di suddivisione della stessa faccia distano meno di 0,578 nm dal lato ideale.

Restano le discontinuità note sotto 17e88d0b di VDD_GPU e d0850378 di LCD_SCLK. Applicando measure_ref di probe.py a questi due UUID prima e dopo, sul PCB e sul selettore, si ritrovano 361.436,254099 e 430.602,643545 µm² esterni alle aperture proprie. Le proiezioni prive di piano già ereditate non aumentano.

| Controllo [CAM](cam.json) su Gerber ed Excellon | Minimo oltre regola µm |
|---|---:|
| Pista verso rame | 0,988993 |
| Pista verso foro | 0,868353 |
| Anello verso rame | 1,160502 |
| Foro verso rame | 0,498777 |
| Foro verso pad | 1,915891 |
| Foro verso foro | 126,368806 |
| Anello radiale oltre 100 µm | 25,000000 |
| A4_B verso rame | 1,163126 |
| A4_B verso foro | 4,293115 |

Rispetto alle riserve G9 e T9 rimangono 2.895,954 e 350 µm. Il rame presso il foro nord a 53 · 4 mm conserva 5,902 µm oltre il raggio di 2,711 mm. Verificati H8105, AON ovest, gli otto ingombri futuri dei rail a 5 V e le prenotazioni per UUID. +1V1_LPDDR4 mantiene 70,829 µm di crescita residua.

Questi margini nominali richiedono ancora verifica delle tolleranze CAM e di foratura, in particolare degli anelli interni, della portata delle alimentazioni, dell'impedenza, della diafonia e dei tempi DDR. La differenza fra A4_B e A5_B è di 1,347049 mm. Restano 109 aperture e 97 avvisi. La scheda non è pronta per produzione o montaggio.
