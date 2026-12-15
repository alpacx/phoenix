# DQ14_A da U2.C9 a U1.A3

**Da 108 a 107 aperture.** Restano 97 reti aperte e 94 avvisi via_dangling. L'unica fusione collega i due pad di LPDDR4_DQ14_A. Da C9 la pista sale verso il bordo nord su In2, aggira G9, attraversa a est del fanout eMMC e rientra su F fino al centro di A3. I due ritorni aggiunti e il nuovo profilo dei fanout DM1_A e DQ15_A liberano l'accesso senza spostare il foro di DQ12_A. Nessun componente spostato e nessun oggetto pregresso eliminato.

## Identità e riproduzione

| Riferimento | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | cf1f1d6f7b0f7c1a918e4ede7d1bb2085d984bc9 |
| layout-auto-108-2ace86d3.json | 543508ebf73547c22947d7f192020b40f692985a28fe2e148c70bd40677ccfe6 |
| Padre dq15b-ponte-nord | 2ace86d3b5b68333626a96408f884f50c66b41a3f33cb8dcd2c603f22d10bf2f |
| [Azioni in µm](actions.json) | eaceee7cc43e532857c30befe85fd26435ed0ded172533496f11e0e96da3c4c5 |
| [PCB](phy-joint.kicad_pcb) | 7b36662a89da066472069591a017efcf7397974e72adc647f8e2ef2fa5cd9d5d |
| [Manifest](manifest.json) | 0fca827c0b242e28fd89339b5214b8dd8e09a0609b100b0d66e0a8632d7b20af |
| [Selettore USB](selector.json) | b3a512685382eb2a3ad9a9368c34024a1faaa4063028125d87d4aa87a3de3a65 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq14a-rientro-est.sh

Il [replay](../replay-dq14a-rientro-est.sh) estrae padre, librerie e controlli dai riferimenti storici. Ricostruisce e ricarica PCB e selettore con KiCad 10.0.7. Il PCB salvato, il progetto, le regole e la tabella delle librerie sono confrontati byte per byte. [Verifica nativa](verifica.json) su 2.008 pad, 393 gruppi con rete ridotti a 392, 1.102 coppie conservate e 1.103 totali, 3.331 controlli e altre quattro coppie sul selettore. [Delta DRC](drc-delta.json) calcolato sul padre per tipo, severità, UUID, coordinate e molteplicità. Zero errori, firme aggiunte o spostate. Il selettore ha le stesse firme del candidato e le stesse aperture per rete.

## Rame aggiunto e verifica della via

L'unica firma rimossa è via_dangling di db122e67-9a0a-4ed0-bc12-252fff264a93, centro 31,6 · 3,8 mm. Identici al padre UUID, rete, tipo, geometria su tutti gli strati, posizione, foro 200 µm e diametro 450 µm. In origine GetConnectedItems trova solo U2.C9 e IsConnectedOnLayer solo F. Dopo il riempimento e la ricarica KiCad vede i due pad e due piste dirette, una su F e una su In2. La [prova per oggetto](verifica.json) è ripetuta con il selettore USB. Distanza dal ritorno comune 0,650000 mm.

Il [percorso ordinato](percorso.json) segue 35 nuovi tratti da 76,2 µm fra la via di C9 e il centro di A3. Sviluppo 28,387063 mm, totale 28,902451 mm con il lancio da C9. Tratto minimo 153,030 µm e svolta massima 43,056°. La nuova via af39779e-6ed9-5723-8966-0ef5baf043d7 a 41,697 · 7,936 mm ha anelli funzionali su In2 e F. Entrambi i pad e i due contatti di strato sono verificati anche su questa via.

| Via | Rete | Centro prima mm | Centro dopo mm | Strati connessi dopo |
|---|---|---|---|---|
| 2d3b4f85 | LPDDR4_DQ15_A | 37,25 · 13,05 | 37,093 · 12,938 | F.Cu, B.Cu |
| 79e63b96 | GND | nuova | 38,246 · 12,803 | In1.Cu, In4.Cu, B.Cu |
| 83535b05 | GND | nuova | 42,4 · 7,38 | In1.Cu, In4.Cu |
| af39779e | LPDDR4_DQ14_A | nuova | 41,697 · 7,936 | F.Cu, In2.Cu |
| eed9064d | EMMC_IO_1V8 | 36,923 · 10,737 | 36,931 · 10,728 | In2.Cu, B.Cu |
| f7422d4f | LPDDR4_DM1_A | 36,65 · 13 | 36,52 · 12,885 | F.Cu, B.Cu |

Sulle vie 2d3b4f85 e f7422d4f restano gli anelli esterni F e B dove KiCad rileva contatto. Le piste insistono sul centro del foro sia all'ingresso sia all'uscita. Su DQ15_A tre dei tratti corti prima sovrapposti all'anello continuano in serie. Su DM1_A l'ultimo tratto prolunga il precedente fino al nuovo centro. Verificati pad, rami e strati prima e dopo.

I [tagli ereditati](inherited.json) e [locali](local.json) coprono 2.523 insiemi distinti del padre e 102 originali modificati. Il taglio indipendente di ciascuna delle 35 nuove piste DQ14_A e di ciascuna via del percorso ripristina la partizione precedente. I rami estesi sono provati anche insieme ai rispettivi originali. Il nuovo PTH GND 79e63b96 intercetta la pista 434f3aaa su B e i piani In1 e In4. Mantiene collegata U8001.A6 interrompendo 3b25ac06 oppure f32752b5. Togliendo anche i ritorni aggiunti, i tagli dei tre oggetti riproducono il padre. Verificate sezioni di raggio 99 µm sul ramo e 79 µm includendo l'innesto originale sul pad.

## Ritorni

343 vie GND comuni a In1 e In4. Fra le distanze dalle vie di segnale o alimentazione alla via comune più vicina, 631 restano invariate e 5 diminuiscono. Verificato anche il selettore con i suoi ritorni specifici.

| Via | Rete | GND prima mm | GND dopo mm | Via di ritorno |
|---|---|---:|---:|---|
| 2d3b4f85 | LPDDR4_DQ15_A | 1,428504 | 1,160876 | 79e63b96 |
| 66b8b933 | LPDDR4_DQ12_A | 0,805062 | 0,578468 | 79e63b96 |
| 9047a49f | LPDDR4_DQ2_A | 1,149826 | 0,794040 | 83535b05 |
| eed9064d | EMMC_IO_1V8 | 1,569163 | 1,559254 | f16f8003 |
| f7422d4f | LPDDR4_DM1_A | 2,025617 | 1,727947 | 79e63b96 |
| af39779e | LPDDR4_DQ14_A | nuova | 0,896295 | 83535b05 |

Le [proiezioni](projection.json) native e con selettore coincidono su 3.584 oggetti. Su 141 oggetti di rame verificati localmente non resta area scoperta oltre gli antipad propri. Ogni piano conserva un solo contorno. In millimetri quadrati si ottengono le seguenti variazioni.

| Piano | Area persa | Area recuperata | Variazione netta |
|---|---:|---:|---:|
| In1.Cu | 0,574787 | 0,218488 | -0,356299 |
| In4.Cu | 0,574787 | 0,218488 | -0,356299 |

Nuova area scoperta su USB_TX1_N 95abe245 pari a 0,000000 µm². Ricomponendo i contorni del piano In4 si passa da 53615,613136 a 53615,613136 µm² entro l'apertura propria di 93c6bc30.

## Lunghezze e limiti residui

Il [bilancio](budget.json) somma il rame planare per rete, incluse le derivazioni. L'ultima colonna indica la crescita ancora disponibile secondo il rispettivo limite storico. Il trattino indica che il padre non specifica quel limite.

| Rete | Prima mm | Dopo mm | Variazione µm | Residuo µm |
|---|---:|---:|---:|---:|
| +1V8_SYS | 110,018369 | 110,065559 | 47,190 | 819,088 |
| EMMC_D0 | 35,392623 | 35,454471 | 61,848 | 24,254 |
| EMMC_IO_1V8 | 57,645317 | 57,647187 | 1,870 | 629,035 |
| EXP_GPIO1 | 104,861902 | 104,972051 | 110,149 | 1272,926 |
| EXP_GPIO2 | 52,679042 | 52,718893 | 39,851 | 7,438 |
| EXP_GPIO3 | 46,661356 | 46,710456 | 49,100 | 90,053 |
| GND | 667,756876 | 667,802400 | 45,524 | 123,614 |
| LPDDR4_DM1_A | 13,570072 | 13,613591 | 43,519 | — |
| LPDDR4_DQ14_A | 0,515388 | 28,902451 | 28387,063 | — |
| LPDDR4_DQ15_A | 20,734364 | 20,730069 | -4,295 | — |
| LPDDR4_DQ15_B | 31,333022 | 31,391800 | 58,778 | — |
| LPDDR4_DQ9_A | 18,271468 | 18,342647 | 71,179 | — |
| VDD_NPU | 67,802575 | 67,803250 | 0,675 | 8,795 |

La parte dati EMMC_D0 misura 20,649031 mm rispetto a 20,665920 mm. La derivazione verso R8001 passa da 14,726703 a 14,805440 mm, svolta massima 44,504°. Conservato il terminale su U8001.A3. EMMC_CLK, SOC_EMMC_CLK, i clock LPDDR4 e il ramo da 600 µm a f7b8a71e restano fermi. I percorsi di DM1_A, DQ9_A, DQ15_A e DQ15_B sono verificati insieme ad A0_A, A1_A, A4_B, A5_B, CKE0_B e RESETN. DQ15_B ha ancora 108,200 µm rispetto al controllo precedente di 31,5 mm.

Il ramo VDD_NPU C434.1–C1623.1 conserva le 35 piste e i cinque PTH. Misura 30,345467 mm, con 54,533 µm di margine rispetto a 30,4 mm. La resistenza stimata del ramo passa da 63,772094 a 63,767790 mΩ a 20 °C, e vale 80,057273 mΩ a 85 °C. Il modello usa rame esterno 35 µm e interno 15,2 µm, barili da 1,6 mm con metallizzazione 20 µm, resistività 17,24 nΩ m e coefficiente 0,00393/°C. A 85 °C con larghezza efficace 80% e metallizzazione di 15 µm stima 101,503866 mΩ. La variazione resta sotto 0,020 mΩ in tutti e tre i confronti.

## Margini geometrici residui

[Misure di rame e foratura](margini.json), [minimi CAM](cam.json) e [sezioni](sections.json). Le distanze seguenti sono eccedenze sulle regole applicate. 2.987 prove di sezione, 162 rimappate, mantenendo i raggi pregressi. PTH spostati 3, aggiunti 3, fori invariati 1010.

| Controllo | Residuo minimo µm |
|---|---:|
| Pista e rame | 0,475351 |
| Pista e foro | 0,497620 |
| Anelli e rame | 0,984263 |
| Corona oltre 100 µm | 25,000000 |
| Foro e rame | 0,445914 |
| Foro e pad | 7,016260 |
| Foro e foro | 3,486494 |
| Foro e rame dopo Excellon | 0,445914 |
| Foro e pad dopo Excellon | 7,016260 |
| Foro e foro dopo Excellon | 3,486494 |
| Corona oltre 100 µm dopo Excellon | 25,000000 |

Le riserve di G9 e T9 mantengono 1072,080 e 1830,000 µm. Restano 1737,601 µm oltre il raggio del foro superiore. Ricontrollati H8105, le riserve AON, gli ingombri futuri dei rami a 5 V e le prenotazioni per UUID.

I margini geometrici minimi sono submicrometrici. Restano da qualificare tolleranze di fabbricazione, impedenza, ritardi e allineamento al DQS del banco LPDDR4, diafonia, cadute di alimentazione e comportamento termico. Scheda incompleta e non qualificata per la produzione.
