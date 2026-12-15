# LPDDR4_CKE0_A fra U2.J4 e U1.C12

**Da 112 a 111 collegamenti aperti su 101 reti.** Il percorso passa a ovest di T9 su In2, fra VDD_NPU e la massa su In3 e torna su In2 fino a U1. Per aprire il varco ho arretrato la transizione di LCD_DC lungo il taglio esistente di In4, spostato R501 e R506 e ricostruito i rami vicini. C1603, C1604, EMMC_D0 e le vie di CPU e NPU restano al loro posto.

## Riproduzione

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cke0-finestra.sh

| Input o risultato | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 671aa6bc4ef0590ce56d7e073917d863f5338cda |
| layout-auto-112-6638780e.json | 60baa30bf0ec551a73be6599591fa8ad886fcb883af06f51cd2b70f35805f85d |
| Padre dq2-varco-est | 6638780e0eed4cb72303179fa133407e856278a633d248b4f6b232c2c110c8cc |
| [Azioni in µm](actions.json) | efb7fd7dd76460d1b9ddf76fd9fdc6cadfddde2f8efcb87749053bbb704885cf |
| [PCB](phy-joint.kicad_pcb) | f23ff9911fe69c552e18e789bc5380f71a4e1ae0418c975b1eb11b44f83d6196 |
| [Selettore USB](selector.json) | 6730e9dabcbcb1fd0403a66ccc38200965ae649364064e20067c7bdba6c9ab98 |

Il [replay](../replay-cke0-finestra.sh) estrae padre, librerie e moduli dai commit fissati, riempie, salva e ricarica PCB e selettore. Progetto, regole e tabella delle librerie invariati. [Verifica nativa](verifica.json) di 2.008 pad, 397 → 396 gruppi con una sola fusione, 1.098 coppie pregresse e una nuova, 3.309 controlli complessivi e altre quattro coppie sul selettore USB. [Delta per oggetto](drc-delta.json) con zero errori e 101 firme residue. Nessuna aggiunta o traslazione. Stesse firme per tipo, severità, UUID, coordinate e molteplicità sul selettore e stesse aperture per rete.

## Connessioni e ritorni

| Via e UUID | Centro XY mm | Contatti KiCad | Distanza da GND comune mm |
|---|---|---|---:|
| CKE0_A 6dd809ab-eff2-41de-9c53-84164f8e5082 | 28,400 · 7,699999 | F → F e B | 1,097724 |
| CKE0_A aab5640e-50fc-4939-af1d-f4c10358c257 | 42,000 · 14,650 | F → F e In2 | 0,583095 |
| CKE0_A 201d9376-c3df-5e10-a45c-c0e6fec6017d | 28,105 · 9,000 | Nuova, B e In2 | 0,765000 |
| CKE0_A 5f3bf7fa-9376-5252-98d5-e29cdd7cf241 | 31,115 · 18,095 | Nuova, In2 e In3 | 1,315770 |
| CKE0_A d3e9d497-f0da-5494-a58d-e4f137d839b0 | 35,225 · 18,605 | Nuova, In3 e In2 | 1,052669 |
| LCD_DC 7c8edfd0-2b45-4b2b-9086-e9736a525c9b | 34,065 · 19,984998 | Spostata, F e In4 | 0,656320 |
| GND e9e466a4-1d3b-55c7-87f1-2b384bd760f3 | 34,342 · 20,580 | Nuova, In1 e In4 verso U4.69 | — |

Le prime due vie risolvono i soli avvisi via_dangling scomparsi. Per entrambe restano uguali UUID, rete, XY, tipo, pila, strati, diametro 450 µm, foro 200 µm e modo di conservazione degli anelli. GetConnectedItems trova per ciascuna via sia U2.J4 sia U1.C12. GetConnectedTracks e IsConnectedOnLayer confermano i contatti diretti nelle due configurazioni. La via LCD_DC era già connessa e priva di avvisi a 35,250 · 18,800 mm. Restano connessi U1.N1, U21.4 e R1813.1.

[Percorso e ritorni](percorso.json) con 341 cuciture comuni e 627 distanze invariate. Migliorano LCD_DC da 1,137155 a 0,656320 mm, ETH_TXD2 da 3,248286 a 1,401008 mm e EXP_GPIO1 da 2,649273 a 1,463200 mm. Resta la differenza di CC_OUT2_N fra le due configurazioni già presente sul padre. [Tagli ereditati](inherited.json) e [controlli locali](local.json) con 2.195 prove pregresse distinte. Ciascuno dei 22 segmenti nuovi di CKE0_A e delle cinque vie del segnale, tolto singolarmente, riporta esattamente alle partizioni del padre. Verificati anche i 50 oggetti riposati con lo stesso UUID, i due segmenti In4, le cuciture indipendenti, i contatti dei due resistori e i tagli combinati sui rami di alimentazione.

## Margini misurati dopo ricarica

| Modifica | Segmenti | Larghezza µm | Oltre regola rame µm | Oltre regola foro µm |
|---|---:|---:|---:|---:|
| CKE0_A B | 1 | 76,2 | 310,699000 | 261,899000 |
| CKE0_A In2 | 13 | 76,2 | 11,969680 | 6,354230 |
| CKE0_A In3 | 8 | 76,2 | 26,298591 | 2,498591 |
| LCD_DC F | 13 | 200 | 4,649231 | 94,328384 |
| LCD_DC In4 | 2 | 200 | 0,498132 | 30,832635 |
| LCD_RESET_N F | 5 | 200 | 9,582138 | 299,282991 |
| ETH_RESET_GPIO_N F | 9 | 200 | 5,355443 | 8,027486 |
| EXP_GPIO1 In2 | 7 | 200 | 7,736209 | 10,939628 |
| VDD_GPU In2 | 7 | 400 | 3,962693 | 5,902272 |
| +1V1_LPDDR4 F | 7 | 200 | 2,000000 | 23,213314 |

[Gerber ed Excellon](margini.json) con 1.005 lavorazioni invariate, una traslata e quattro nuove. [Residui minimi](cam.json) in µm sulle vie. Anello verso rame 0,499776, foro verso rame 0,498628, foro verso land 19,881900, fra fori 148,539890. La coordinata Y di LCD_DC differisce di 2 nm dalla diagonale esatta per trattenere il riferimento sotto due attraversamenti. Il foro esportato cade a 19,985 mm e la corona minima effettiva misura 124,998 µm. La finestra M6 conserva 3,732725 µm.

R501 passa da 34,700 · 23,500 a 34,668 · 23,574 mm. R506 passa da 34,490 · 21,990 a 34,490 · 22,156 mm. Faccia, rotazioni, 22 Ω e reti dei pad invariati. Distanza fra i courtyard di 28 µm, rame dei pad oltre regola di almeno 23,205194 µm. ETH_TXD0, PHY_TXD0 e ETH_TXCLK conservano i contatti. PHY_TXCLK fra R506.2 e U5.20 resta aperta. [2.573 sezioni](sections.json), otto riserve dei rail e [19 limiti di ritorno](budget.json) verificati. Distanze minime da G9 di 3,365207 mm e da T9 di 11,927814 µm. Riserve di terzi e meccanica rispettate.

## Piani e alimentazioni

Coincidono le [3.392 proiezioni](projection.json) native e del selettore. Sui tratti e pad modificati l’area scoperta è nulla al netto dei singoli antipad propri. Perdita e guadagno su In1 di 1,356375 e 0,187303 mm², su In4 di 0,890411 e 0,728523 mm². Le parti delle perdite esterne agli antipad delle vie interessate misurano 4.616,137406 e 5.280,043129 µm². Nessuna intersezione con il rame finale o con il rame conservato. Il taglio accorciato di In4 restituisce il riferimento a e1413c29, 94ae317e e e95f10f0. Restano due discontinuità pregresse, leggermente ridotte, sotto VDD_GPU 17e88d0b da 361.436,773 a 361.436,254 µm² e LCD_SCLK d0850378 da 430.602,725 a 430.602,644 µm².

VDD_GPU su In2 è centrata sulla via 640dbac4. I due estremi 5870fa9c ed ebd75c09 prima distanti 383,447 µm con sole calotte sovrapposte ora coincidono. Sezione continua verificata di 398 µm sul ramo da 400 µm verso L402.2. La lunghezza totale passa da 53,942901 a 54,639015 mm, con incremento geometrico locale di 1,740284 quadrati. Rami paralleli del PMIC invariati. Su +1V1_LPDDR4 gli assi del lancio arrivano a 82,680 µm dal centro di U2.W12 anziché 223,607 µm. Sezione continua di 198 µm verso L403.2 e ramo da 600 µm su In3 invariato. Totale da 341,210019 a 341,277845 mm con crescita residua di 70,829 µm.

LCD_DC scende da 23,801238 a 23,015834 mm, ETH_RESET_GPIO_N da 81,552958 a 81,041821 e EXP_GPIO1 da 105,913993 a 105,016103. LCD_RESET_N passa da 23,983166 a 23,988234 mm. Larghezze conservate e svolte interne ai tratti ricostruiti inferiori a 45°. CKE0_A misura 25,226980 mm inclusi i lanci sul fronte, con svolta massima sul percorso aggiunto di 43,282° per eccesso. Servono ancora verifiche di timing rispetto al clock, impedenza, stub, diafonia, caduta e riscaldamento dei rail, compatibilità elettromagnetica e tolleranze CAM e di montaggio.
