# DQ0_A fra U2.B2 e U1.B6

**Sulla copia rimangono 88 aperture su 82 reti.** Il [manifest](manifest.json) aggiunge una sola coppia alle 1.121 del padre. La [ricarica KiCad](verifica.json) verifica 3.385 controlli e una sola fusione tra i 374 gruppi iniziali di 2.008 pad. Non cambia la sagoma da 90 × 40 mm a sei strati. Restano identici progetto, regole, librerie, impronte, pin e componenti.

## Riproduzione

Dalla radice del worktree eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq0a-due-livelli.sh` con TMPDIR impostata e PHOENIX_REGISTRY rivolto al registro se separato. Il [replay](../replay-dq0a-due-livelli.sh) ricostruisce il PCB in una copia temporanea con KiCad 10.0.7+dfsg-1. Gli input geometrici sono [azioni](actions.json) e [percorso](route.json). Il confronto finale comprende la ricarica del padre e del candidato, i risultati numerici e le firme DRC.

- Registro `e9ea1fc3264015c0fda4dac02f9286fea0c13c92`, manifest `layout-auto-89-7cf1e0c7.json` con SHA-256 `f9bc2f8fe8712fef1a774b24a5d032eb4faffe6c955801fe30292e3974a0f3ad`.
- [Padre](../dq6b-doppio-varco/report.md) con 89 aperture su 83 reti, SHA-256 `7cf1e0c7716d24986377555542fb01fb8774e7c554a7d93fa5a6b53baa58f8b1`.
- [Candidato](phy-joint.kicad_pcb) con SHA-256 `6d7f00b2ddf7deee752eed038fc2da721c8d67914fa9bea4116fc93b581d0bd4`.

## Rame e continuità

I 68 segmenti da 76,2 µm su In3 collegano le due uscite di DQ0_A. La geometria recupera il percorso settentrionale e conserva al loro posto A2_A 66d3bd13, CKE0_A, CS0N_A e il lancio U1 di DM0_A. Il nuovo tratto su B di DM0_A parte da 16e15de3, ora con contatti F e B, e torna su In3 con 7be0a387-70f9-58e7-bdb7-4633e6afcaa6 a 41,728 × 6,005 mm. La verifica di entrambi gli strati conserva U1.B7 e U2.C3 connessi. Il lancio di DQ7_A a 39,043 × 14,842 mm conserva 5,307 µm di sovrapposizione al pad U1.C6 e 119,693 µm fra pad e foro. Il ramo di DQ8_A passa per 40,870 × 4,740 mm. EMMC_CLK cambia strato a 43,085065 × 10,677573 mm.

Il [DRC](drc.json) lascia 66 avvisi via_dangling. Il [delta per oggetto](drc-delta.json) mantiene tutte e 66 le firme residue e non aggiunge o sposta avvisi. Le due vie risolte mantengono UUID, rete, posizione, geometria da 450/200 µm e anelli. KiCad verifica il contatto fra rame e via su F e In3 e trova entrambi i pad da ciascuna via.

| UUID | Centro in mm | Prima su F | Dopo su F e In3 |
| --- | --- | --- | --- |
| d4c5f20b-cf27-4183-8f2e-0eb16146e219 | 38,5 × 13,50 | U1.B6 | U1.B6 e U2.B2 |
| e398de43-dd1f-4ee4-989a-f37dc7a20417 | 26,8 × 3,15 | U2.B2 | U1.B6 e U2.B2 |

Il [selettore USB](selector.json) ripete quattro connessioni USB, 1.122 coppie e 2.263 controlli locali. Corrispondono al candidato tutte le firme, le risoluzioni e le aperture per rete. I [tagli ereditati](inherited.json) coprono 4.510 insiemi distinti. I [tagli locali](local.json) verificano anche le [piste ritoccate](touched.json), le interruzioni su DM0_A e il [nuovo percorso](percorso.json). Ogni singola interruzione di DQ0_A ripristina la partizione precedente. I [recuperi](continuita.json) conservano anche CS0N_A e DQ6_B.

## Ritorni e margini residui

Le 354 masse comuni rimangono connesse ai due piani. Nessuna delle 670 distanze preesistenti aumenta. I [ritorni](return.json) di DQ0_A distano 0,577170 e 1,300000 mm. La nuova via DM0_A dista 1,468335 mm da 8b8e1c40, con 331,665 µm residui su 1,80 mm. Le distanze delle tre vie mosse passano da 1,077079 a 1,024477 mm per DQ7_A, da 0,594728 a 0,590339 mm per DQ8_A e da 0,769761 a 0,612676 mm per EMMC_CLK.

Le [proiezioni](projection.json) coincidono sul PCB nativo e con selettore. Il confronto grezzo del riempimento di VBUS_RAW fd71b5b8 differisce di 0,0221885 µm². Escluse le aperture locali, la parte scoperta su In2 resta 12.148,5855805 µm² in entrambi i casi, con incremento nullo. Nessuna nuova superficie scoperta su 5.381 proiezioni. I [vincoli](guard.json) lasciano almeno 652,723 µm dalla riserva U2.G9 e 301,270 µm dalla riserva U2.T9.

| Rete | Rame planare prima in mm | Dopo in mm |
| --- | ---: | ---: |
| DQ0_A | 1,222495 | 39,083055 |
| DQ2_A | 34,814303 | 34,814202 |
| DQ6_A | 24,392092 | 24,747593 |
| DQ7_A | 34,989982 | 34,989411 |
| DQ8_A | 27,862000 | 27,861800 |
| DM0_A | 36,711026 | 33,052111 |
| CS0N_A | 33,033413 | 25,130254 |
| A1_B | 42,900456 | 42,900456 |
| A5_B | 17,736613 | 17,677418 |
| CKE0_B | 25,765944 | 25,765744 |
| EMMC_CLK | 26,356226 | 26,356226 |
| EMMC_RESET_N | 11,495947 | 11,495819 |

Le lunghezze escludono i barilotti. Rispetto alle soglie geometriche locali di 40, 25 e 35 mm rimangono rispettivamente 916,945 µm su DQ0_A, 252,407 µm su DQ6_A e 10,589 µm su DQ7_A. DQ6_A cresce di 355,501 µm. Il [bilancio](budget.json) lascia 330,085 µm di incremento su reset. CLK ripartisce 22,821500 mm su F e 3,534726 mm su B.

Verificate [6.314 sezioni](sections.json), [319 tratti e quattro vie](margini.json). I minimi oltre le distanze richieste sono 0,548944 µm pista-rame, 0,399953 µm pista-foro, 0,499217 µm foro-rame nominale, 19,046256 µm foro-pad e 125,945310 µm foro-foro. La [verifica Gerber ed Excellon](cam.json) lascia solo 0,070705 µm fra foro e rame oltre il requisito e 24,568081 µm oltre i 100 µm di anello. Questi residui numerici non qualificano le tolleranze di produzione. Restano da qualificare ritardi e skew DDR, integrità dei segnali, alimentazioni e comportamento termico. Assemblaggio non autorizzato.
