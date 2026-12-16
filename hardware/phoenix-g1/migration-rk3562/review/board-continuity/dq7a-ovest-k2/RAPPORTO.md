# DQ7_A a ovest di K2 fra U2.B4 e U1.C6

**Da 106 a 105 aperture.** Restano 96 reti aperte e 92 avvisi via_dangling. La chiusura di LPDDR4_DQ7_A risolve due avvisi via_dangling. Il passaggio lascia fermi il ponte fra K3 e K6, A0_A, CS0, A1_A e le linee dati eMMC.

## Identità e riproduzione

| Riferimento | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | c771d49e756a81390bd891a70c7b59b8b567a339 |
| layout-auto-106-f30c3bfe.json | 97f6faa95095f83d98b1b306522c007bfcbfc803b2313b9cadf867f2416d5c96 |
| Padre c15-arco-cke | f30c3bfe5ac667465366e57fd70f0d14e284210c3c6ceb7880a82b0284bc915e |
| [Azioni in µm](actions.json) | c778866c2fb5d65e1dab1c860884484b9b234c7a69949690d86aadbd7a70d977 |
| [PCB](phy-joint.kicad_pcb) | 21b0ff9e8a867fb99723a801c709841131e020527b97c09ec71c80bee0859576 |
| [Manifest](manifest.json) | 30207546f50b3d4d0a5297d393c5d53e9c5289e8bdc677eaf7bd8e507aecc8b6 |
| [Selettore USB](selector.json) | 1db3aa8561757eca12f22d40dddf4a63143c3136654c1a9e32b08336d1ac7f2f |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq7a-ovest-k2.sh

Il [replay](../replay-dq7a-ovest-k2.sh) estrae padre, librerie e controlli dai riferimenti storici. Ricostruisce e ricarica PCB e selettore con KiCad 10.0.7. Il PCB salvato, il progetto, le regole e la tabella delle librerie sono confrontati byte per byte. [Verifica nativa](verifica.json) su 2.008 pad, 391 gruppi con rete ridotti a 390, 1.104 coppie conservate e 1.105 totali, 3.345 controlli e altre quattro coppie sul selettore. [Delta DRC](drc-delta.json) calcolato sul padre per tipo, severità, UUID, coordinate e molteplicità. Zero errori, firme aggiunte o spostate. Il selettore ha le stesse firme del candidato e le stesse aperture per rete.

## Rame e interruzioni

Il [percorso](percorso.json) raggiunge dal lato di U2 il margine ovest di K2 passando a ovest del foro di +1V8_SYS. Si mantiene a est di DQ5_B e fuori dalla riserva T9. Su In3 passa a sud di U2 e a ovest di U1, fra i rami NPU e CPU. Torna su In2 fra CKE0_A e GPIO1. Le 54 piste nuove da 76,2 µm misurano in totale 33,949850 mm su tre tratti di 27, 16 e 11 segmenti. Il tratto più breve misura 159,728 µm. Svolta massima 44,006°. Con i due lanci esistenti su F lo sviluppo planare è 34,781466 mm.

| Via senza modifiche | Posizione mm | Pad iniziale su F | Pad finali | Contatti finali |
|---|---|---|---|---|
| 468f9b90-a47f-495a-a9f5-1ed06b7529c8 | 28,4 · 3,15 | U2.B4 | U2.B4 e U1.C6 | F e In2 |
| 1a0b7632-efae-4585-b7bc-6398c77f3196 | 39,1 · 14,8 | U1.C6 | U2.B4 e U1.C6 | F e In2 |

Rimosse solo queste due firme. KiCad conferma sul PCB e sul selettore che rete, UUID e coordinate sono invariati. Entrambe le vie conservano il diametro da 450 µm e il foro da 200 µm, con due pad e due piste dirette su strati distinti per via. Le due nuove vie di DQ7_A hanno diametro 450 µm, foro 200 µm e contatti In2 e In3. Interrompendo ciascuna delle quattro vie o ciascuno dei 54 segmenti nuovi si ripristinano esattamente i gruppi del padre. Ricontrollati anche [i tagli ereditati](inherited.json) e [quelli regionali](local.json) su 2.675 insiemi pregressi distinti e 98 oggetti originali modificati. Le prove includono gruppi di più oggetti e gli allungamenti dei tratti precedenti. Nessuna pista pregressa eliminata.

## Ritorni

344 vie GND comuni a In1 e In4. Fra le distanze dalle vie di segnale o alimentazione alla via comune più vicina, 625 restano invariate e 12 diminuiscono. Verificato anche il selettore con i suoi ritorni specifici.

| Via | Rete | GND prima mm | GND dopo mm | Via di ritorno |
|---|---|---:|---:|---|
| 35abb989 | LPDDR4_A1_A | 0,707107 | 0,576232 | bac5c1c7 |
| 487d86a6 | VDD_NPU | 0,970630 | 0,967997 | cb90a86b |
| 56799394 | +1V1_LPDDR4 | 0,713753 | 0,707651 | bac5c1c7 |
| 640dbac4 | VDD_GPU | 1,058186 | 1,030587 | cb90a86b |
| 7365480a | LPDDR4_A1_B | 0,679154 | 0,588863 | 2fd7295f |
| 82312c2d | +1V1_LPDDR4 | 0,707549 | 0,651805 | 92841e25 |
| 9b13976e | LCD_RESET_N | 1,883931 | 0,576782 | 44b7cbce |
| a3efc9ee | RESET_N | 0,841543 | 0,763024 | 957c0b19 |
| a6169965 | VDD_CPU | 1,620470 | 0,576265 | 44b7cbce |
| b55458df | LPDDR4_A0_A | 1,044823 | 1,044706 | 2fd7295f |
| d3e9d497 | LPDDR4_CKE0_A | 1,052669 | 0,861931 | 44b7cbce |
| e2ee3223 | LPDDR4_A0_A | 1,353698 | 1,222392 | bac5c1c7 |
| c3ed9ea3 | LPDDR4_DQ7_A | nuova | 0,592720 | 44b7cbce |
| cee409ce | LPDDR4_DQ7_A | nuova | 0,877548 | 957c0b19 |

Le [proiezioni](projection.json) native e con selettore coincidono su 3.705 oggetti. Su 151 oggetti di rame verificati localmente non resta area scoperta oltre gli antipad propri. Ogni piano conserva un solo contorno. In millimetri quadrati si ottengono le seguenti variazioni.

| Piano | Area persa | Area recuperata | Variazione netta |
|---|---:|---:|---:|
| In1.Cu | 1,119366 | 1,017428 | -0,101938 |
| In4.Cu | 1,119366 | 1,017428 | -0,101938 |

Nuova area scoperta su USB_TX1_N 95abe245 pari a 0,000000 µm². Ricomponendo i contorni del piano In4 si passa da 53615,613136 a 53615,611587 µm² entro l'apertura propria di 93c6bc30.

Nuova via 44b7cbce-e22c-5c6c-a820-691e085c5b2e di GND a 35,974 · 18,951 mm con contatti su In1.Cu e In4.Cu.

Nuova via c3ed9ea3-b922-51a1-8b09-4b1884230034 di LPDDR4_DQ7_A a 35,405 · 19,117 mm con contatti su In2.Cu e In3.Cu.

Nuova via cee409ce-db80-5904-869c-23edef08f08d di LPDDR4_DQ7_A a 29,669 · 17,345 mm con contatti su In2.Cu e In3.Cu.

Sulle vie 487d86a6 di VDD_NPU e a3efc9ee di RESET_N restano gli anelli esterni e quelli connessi. Sulla via 9b13976e di LCD_RESET_N restano F e In3. Conservati fori, diametri, pad e strati di contatto. KiCad conferma la continuità con U4.69 di ogni via di massa modificata. Sul lato di K2 la coppia 090d6f11 e 92841e25 conserva il contatto reciproco degli anelli. 2fd7295f raggiunge anche gli anelli di 090d6f11 sui sei strati, sulla stessa rete di massa con una sovrapposizione radiale di 24,271 µm e un residuo fra i fori di 0,729 µm. Le connessioni aggiuntive sono verificate su entrambi i PCB.

L'unico gruppo di piste invariate che interseca la variazione del piano è su F presso K1. I nove segmenti di +1V1_LPDDR4 restano coperti fuori dall'apertura della propria via 82312c2d, confrontata nelle due posizioni. Su In4 ogni intersezione riguarda rame modificato. Sul contorno della via fissa 5f3bf7fa di CKE0_A la differenza booleana evidenzia 0,042998 µm² lungo un lato del poligono a 24 lati. I quattro vertici distano al massimo 0,778 nm dalla faccia dell'apertura propria, nelle due configurazioni. Il ritaglio rispetto alla stessa apertura del piano lascia 0 µm². Per entrambi i piani il replay verifica nuovamente ciascuna area persa sia in configurazione nativa sia con il selettore.

## Lunghezze e limiti residui

Il [bilancio](budget.json) somma il rame planare per rete, incluse le derivazioni. L'ultima colonna indica la crescita ancora disponibile secondo il rispettivo limite storico. Il trattino indica che il padre non specifica quel limite.

| Rete | Prima mm | Dopo mm | Variazione µm | Residuo µm |
|---|---:|---:|---:|---:|
| +1V1_LPDDR4 | 341,277845 | 341,228523 | -49,322 | 120,151 |
| EXP_GPIO1 | 104,972051 | 105,043289 | 71,238 | 1201,688 |
| EXP_GPIO3 | 46,710456 | 46,753188 | 42,732 | 47,321 |
| GND | 667,780383 | 667,771280 | -9,103 | 154,734 |
| LCD_BL_PWM | 16,772331 | 16,780767 | 8,436 | 38,776 |
| LCD_DC | 23,015834 | 23,240149 | 224,315 | — |
| LCD_RESET_N | 23,988234 | 24,096228 | 107,994 | — |
| LPDDR4_CKE0_A | 25,226980 | 25,226618 | -0,362 | — |
| LPDDR4_DQ7_A | 0,831616 | 34,781466 | 33949,850 | — |
| RESET_N | 161,968244 | 161,803087 | -165,157 | 417,785 |
| VDD_CPU | 106,500879 | 106,446545 | -54,334 | 1806,432 |
| VDD_GPU | 54,951676 | 54,943103 | -8,573 | — |
| VDD_NPU | 67,803250 | 67,751061 | -52,189 | 60,984 |

L'unico componente spostato è C1603 sul retro, da 36 · 20 a 35,99376 · 20,195386 mm. Invariati orientamento, valore, lato e geometria dei pad. La massa di C1603.2 conserva 229 µm di erosione radiale fino alla via cb90a86b. Su K2 e N2 sono confermati almeno 149 µm lungo le piste e 143 µm attraversando i pad. Le prove di erosione comuni ai due pad danno limiti da 143,5438 a 143,5472 µm. La derivazione da 1,1 V entra sulla dorsale larga 600 µm a 30,200 · 15,582 mm, 82 µm a sud dell'innesto precedente. Il percorso fino ad a335b234 conserva 249 µm di erosione radiale. I gruppi di pad dopo interruzioni contigue da uno a quattro elementi fra 4dfab911 e a335b234 corrispondono al padre per ogni posizione del taglio. Il ramo CPU mantiene 249 µm di erosione tra i condensatori e 199 µm fino alla via a6169965.

I 35 tratti del ponte NPU a C1623 sono invariati e restano 54,533 µm sul limite di 30,4 mm. Sulla derivazione da 500 µm attraverso 487d86a6 il tratto sul retro cresce di 97,967 µm. Quello su In2 si riduce di 150,156 µm. L'estremità circolare di 41af15b8 tocca il bordo arrotondato di C1623.1. L'area di intersezione interna calcolata sui poligoni KiCad cresce da 37024,44 a 37089,45 µm², con 174 µm di erosione radiale confermati fra il centro del pad e la via. La tabella riporta la resistenza stimata della derivazione includendo il foro da 0,30 mm per uno spessore di 1,6 mm, rame esterno 35 µm e interno 15,2 µm.

| Temperatura °C | Fattore larghezza | Metallizzazione µm | Prima mΩ | Dopo mΩ |
|---|---:|---:|---:|---:|
| 20 | 1,0 | 20 | 4,671623 | 4,427518 |
| 85 | 1,0 | 20 | 5,864990 | 5,558528 |
| 85 | 0,8 | 15 | 7,511220 | 7,128143 |

Il confronto delle somme di resistenza delle sole piste modificate dà una riduzione per CPU, GPU, NPU e +1V1_LPDDR4. È un confronto geometrico del rame. Correnti reali e cadute ai carichi richiedono misure. Restano invariati l'accesso a CLKP_B, C14–C15, i percorsi DQ14_A e DQ15_B e il ramo dati con pull-up di EMMC_D0. Ricontrollata l'intera CKE0_A sui quattro tratti B, In2, In3 e In2.

## Margini geometrici residui

[Misure di rame e foratura](margini.json), [minimi CAM](cam.json) e [sezioni](sections.json). Le distanze seguenti sono eccedenze sulle regole applicate. 3.154 prove di sezione, 69 rimappate, mantenendo i raggi pregressi. PTH spostati 12, aggiunti 3, fori invariati 1004.

| Controllo | Residuo minimo µm |
|---|---:|
| Pista e rame | 0,758760 |
| Pista e foro | 0,703433 |
| Pad e rame | 5,376459 |
| Pad e foro | 1,760000 |
| Anelli e rame | 0,499709 |
| Corona oltre 100 µm | 25,000000 |
| Foro e rame | 0,499396 |
| Foro e pad | 4,483286 |
| Foro e foro | 0,401839 |
| Foro e rame dopo Excellon | 0,499396 |
| Foro e pad dopo Excellon | 4,483286 |
| Foro e foro dopo Excellon | 0,401839 |
| Corona oltre 100 µm dopo Excellon | 25,000000 |
| Courtyard C1603 e C1644 | 44,614000 |

Le riserve di G9 e T9 mantengono 3741,450 e 8,917 µm. Restano 14853,457 µm oltre il raggio del foro superiore. Ricontrollati H8105, le riserve AON, gli ingombri futuri dei rami a 5 V e le prenotazioni per UUID.

I margini geometrici minimi sono submicrometrici. Restano da qualificare tolleranze di fabbricazione, impedenza, ritardi e allineamento al DQS del banco LPDDR4, diafonia, cadute di alimentazione e comportamento termico. Scheda incompleta e non qualificata per la produzione.
