# D2–E3 con cambio di strato sotto l’eMMC

Il ponte GND da 200 µm sul fronte di U1 unisce D2 ed E3. Sulla scheda ricaricata in KiCad 10.0.7 restano **93 collegamenti aperti su 86 reti**. Il [manifest](manifest.json) registra la sola unione, il padre e le 1.117 coppie verificate.

| Riferimento | Identificatore |
|---|---|
| origin/hardware dal registro | 1dd0bd081101666eae103dcb3483087352b2a9be |
| layout-auto-94-7489f22d.json | af1d92866a82a4a67aef1c11574eab68a14d94a9658810eba522598460c32b46 |
| dq12a-varco-e4 | 7489f22d5b97befe4d0267857ef417df2986ee6f362a7ca19a7d1bd206d8273b |
| [PCB](phy-joint.kicad_pcb) | c59c101b7ba36f2677eb116344230cf9729e4f26c29d749e937f4fafc046db71 |
| [Con selettore](selector.json) | c168e018ce830e02d1b0f9a060640ed7a8d457bb6492723311cbbf79f9b6c575 |

## Percorso e ritorni

[Azioni](actions.json) e [percorso](route.json) partono dal rame adottato. Componenti, regole, progetto e librerie restano invariati. In totale cambiano 215 oggetti e se ne aggiungono 33. Tutte le PTH interessate sono da 450/200 µm.

- DQ5_A da B5 passa fra A1 e A2. La via 5a95b65e a (36,517 · 12,855) mm porta il segnale da F.Cu a In3.Cu. In F1 la via 343243ff riceve la pista da In3.Cu anziché da F.Cu e mantiene tutti gli anelli. [Ritorno](return.json) a 79e63b96 di 1,729782 mm, con 70,218 µm residui sul limite di 1,80 mm.
- La via 2d3b4f85 di DQ15_A passa a (39,148 · 10,767) mm nella fila D libera di U8001. Il percorso frontale si allunga e quello posteriore si accorcia. DQ6_A passa a est. La cucitura dca52b32 a (39,646 · 10,417) mm collega In1 e In4 con 596 pad GND raggiunti sulla scheda base, incluso U4.69. Il ritorno di DQ15_A scende da 1,160876 a 0,608690 mm e quello di VDD_NPU su 9199569a da 1,195033 a 0,888487 mm.
- EXP_GPIO2 passa a sud della nuova via di DQ5_A. Riposati insieme DQ15_B, +1V8_SYS, EMMC_D0 e GPIO1 su In2, A0_A e A1_A su In3 e i tratti di VDD_NPU intorno alla fila libera. Conservati i cambi di larghezza della dorsale e il contatto di C1623.
- Conservate le 348 cuciture comuni ai piani e aggiunta una. Nessun aumento sulle 659 distanze di ritorno preesistenti. Confermati i contatti sulle due configurazioni dal [controllo elettrico](electrical.json).

## Verifiche

- [Continuità](verifica.json) sui 2.008 pad, da 379 a 378 gruppi. Le 1.116 coppie del padre, D2–E3 e 2.258 controlli locali e di banco passano sia sulla copia sia col selettore, insieme alle quattro coppie USB. [Recuperi](continuita.json) con CS0 confermata e 12 delle 14 unioni di dq5-dm contro 11 nel padre. Restano B1–E11 e B2–F11 presso la riserva G9.
- [Delta per oggetto](drc-delta.json) con 72 avvisi via_dangling identici per UUID, posizione e molteplicità. Zero errori, firme aggiunte, rimosse o spostate. Il selettore è confrontato con le firme della copia.
- [Interruzioni](local.json) con 3.481 insiemi distinti ereditati, 215 prove sugli oggetti ritoccati e 19 sui tratti aggiunti o suddivisi. Il solo taglio del ponte ripristina i gruppi del padre. Verificate le 12 cuciture indipendenti singolarmente e insieme. Superate [4.373 prove di sezione](sections.json).
- [Piani](projection.json) con 4.312 proiezioni uguali nelle due configurazioni, nessun peggioramento e nessuna nuova lacuna su USB_TX1_N. Nessuna area scoperta oltre gli antipad propri sui tratti modificati, compresi DQ15_B e A0_A presso 01d5f130.
- [Riserve](guard.json) con distanze minime in mm di 1,776041 da G9, 0,984879 da T9, 22,211112 da AON West e 0,576285 oltre il vincolo al foro a (53 · 4) mm. Invariati i tratti riservati e verificate le maggiorazioni future dei rail.
- [Rame e CAM](cam.json) su 245 piste e tre vie, compresi Gerber ed Excellon. Residui minimi in µm di 0,495996 pista–rame, 0,557535 pista–foro, 0,499396 foro–rame, 158,690397 foro–foro, 15,236850 foro–land, 54,984682 anello–rame e 25 sull’anello minimo. I margini sotto il micrometro sono geometrici nominali.

## Margini elettrici

| Rete | Variazione in µm | Residuo in µm |
|---|---:|---:|
| GND | −2,003 | 52,391 |
| +1V8_SYS | −8,265 | 710,184 |
| EMMC_D0 | −63,091 | 176,863 |
| EXP_GPIO1 | −19,290 | 1.344,747 |
| EXP_GPIO2 | −2,588 | 588,142 |
| EXP_GPIO3 | −2,013 | 49,334 |
| VDD_NPU | −2,006 | 61,346 |
| LPDDR4_A1_A | −2,831 | 24,998 |
| LPDDR4_DQ15_B | −2,035 | 22,380 sul massimo di 31,5 mm |
| LPDDR4_DQ9_A | −4,848 | 29,848 sul limite di crescita di 25 µm |

Tutti i [margini ereditati](budget.json) restano non negativi. Il ponte NPU misura 30,345105 mm con 54,895 µm residui su 30,4 mm. La stima più alta a 85 °C passa da 101,5075 a 101,3444 mΩ con fattore di larghezza 0,8 e metallizzazione di 15 µm.

La sola rete modificata che cresce è DQ5_A. Passa da 37,282386 a 40,111017 mm di pista, più un cambio strato. Le altre riduzioni in µm sono 2,004 su A0_A, 19,714 su DM1_A, 8,431 su DQ12_A, 16,808 su DQ14_A, 89,659 su DQ15_A e 34,724 su DQ6_A. La deviazione angolare massima DDR sui tratti interessati è inferiore a 44,651°. Restano aperte le qualifiche CAM, elettriche, di temporizzazione e integrità del segnale.

## Riproduzione

Dalla radice del worktree, con TMPDIR e runtime KiCad del server disponibili, eseguire

```bash
export PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo"
bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-d2-fila-libera.sh
```

Il replay ricostruisce il PCB su copia dal commit indicato, confronta i file CAD e le evidenze e rigenera il DRC del padre e delle due configurazioni. I riferimenti storici recuperano le dipendenze del controllo.
