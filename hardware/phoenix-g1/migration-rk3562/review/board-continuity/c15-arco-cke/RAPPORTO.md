# Ritorno di U1.C15 attraverso C14

**Da 107 a 106 aperture.** Restano 97 reti aperte e 94 avvisi via_dangling. L'unica fusione unisce la massa isolata di C15 al gruppo di C14, C13, B14 e U4.69. Una nuova pista di 472 × 200 µm su F a y 14,418 mm attraversa il varco liberato spostando il lancio CLKP_B a est e ridisegnando l'arrivo CKE0_B. Tre reti interessate. Nessun componente o foro aggiunto e nessun oggetto del padre eliminato.

## Identità e riproduzione

| Riferimento | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 9f1365b14f65e248db9bb51bff8ed38530a60abd |
| layout-auto-107-7b36662a.json | 8917738b7f0fcc4cf4da95c675ae23eaf18c7100f6a2453142657a81ec9ca1e2 |
| Padre dq14a-rientro-est | 7b36662a89da066472069591a017efcf7397974e72adc647f8e2ef2fa5cd9d5d |
| [Azioni in µm](actions.json) | 24d03c51f5e864831ba3df45c1f9cf0f4895632a89e73c273e0c4f05f09d0dcf |
| [PCB](phy-joint.kicad_pcb) | f30c3bfe5ac667465366e57fd70f0d14e284210c3c6ceb7880a82b0284bc915e |
| [Manifest](manifest.json) | 90cbe6297389df670fdfe53ca981957ff59cf9ccfe5e170bd48e2d5be19eeb7f |
| [Selettore USB](selector.json) | 47c00334701560316d9ca5ca6e200f6849bd84fcd70779aa0d18fca256e485b8 |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-c15-arco-cke.sh

Il [replay](../replay-c15-arco-cke.sh) estrae padre, librerie e controlli dai riferimenti storici. Ricostruisce e ricarica PCB e selettore con KiCad 10.0.7. Il PCB salvato, il progetto, le regole e la tabella delle librerie sono confrontati byte per byte. [Verifica nativa](verifica.json) su 2.008 pad, 392 gruppi con rete ridotti a 391, 1.103 coppie conservate e 1.104 totali, 3.338 controlli e altre quattro coppie sul selettore. [Delta DRC](drc-delta.json) calcolato sul padre per tipo, severità, UUID, coordinate e molteplicità. Zero errori, firme aggiunte o spostate. Il selettore ha le stesse firme del candidato e le stesse aperture per rete.

## Continuità del rame

Prima dell'intervento C15 costituiva da sola un'isola. Dopo il riempimento, KiCad identifica sul ponte esattamente il gruppo precedente di C14 più C15. I pad connessi al ponte sono 594 in configurazione nativa e 595 con USB. La rimozione della sola pista ripristina la partizione del padre. Reintrodotta la pista, tornano tutti i collegamenti del candidato.

I [tagli ereditati](inherited.json) e [locali](local.json) coprono 2.598 insiemi distinti del padre e i 26 oggetti originali modificati, oltre a prove sui rami accoppiati. Per le interruzioni su GND la verifica taglia gli stessi oggetti anche sul padre e ricalcola l'unione dei soli gruppi C14 e C15. Il ponte e il collegamento a B14 conservano la sezione dopo erosione di 99 µm per bordo.

La via CKE0_B 6a758a7f-7d5f-4dce-bf57-46643248886b era già collegata fra U2.P4 e U1.C16 sul padre. Si sposta da 44 · 14,65 a 44,085 · 14,83 mm. Restano diametro 450 µm, foro 200 µm e contatti diretti su F e In3 con le stesse piste e gli stessi pad. Conservati i due anelli esterni e l'anello funzionale di In3. Il taglio isolato della pista 874aeffc conserva la connessione per la sovrapposizione fra l'anello F e il pad C16. Il tratto completo su In3 misura 24,903934 mm su 26 segmenti. Svolta massima 43,119°. I controlli sono ripetuti sul selettore.

Il [percorso](percorso.json) di CLKP_B da B15 alla via 45cc55a9 mantiene ordine e UUID dei 19 segmenti e larghezza 76,2 µm. Lunghezza da 1,074264 a 1,372587 mm, svolta massima da 45° a 29,517°. Entrambe le vie di CLKP_B conservano gli avvisi e le coordinate. CLKP_B resta aperta verso U2.P8. CLKN_B e la coppia del banco A sono invariati.

Per rispettare il limite storico di GND ho accorciato i quattro tratti da 400 µm sul retro tra b8deed8c e 11cab8e5. I gomiti rimangono nei pad di C1618.2 e C1609.2 e il [controllo di sezione](sections.json) unisce entrambe le piazzole e i due centri di foratura dopo erosione di 199 µm. Sviluppo da 4,223809 a 3,729792 mm. La svolta più ampia, interna al pad di C1609, passa da 102,031° a 79,169°. L'accorciamento di 494,017 µm supera la lunghezza del nuovo ponte di 22,017 µm.

## Ritorni

343 vie GND comuni a In1 e In4. Fra le distanze dalle vie di segnale o alimentazione alla via comune più vicina, 636 restano invariate e una diminuisce. Verificato anche il selettore con i suoi ritorni specifici.

| Via | Rete | GND prima mm | GND dopo mm | Via di ritorno |
|---|---|---:|---:|---|
| 6a758a7f | LPDDR4_CKE0_B | 0,770146 | 0,603738 | 2a5445b9 |

Le [proiezioni](projection.json) native e con selettore coincidono su 3.609 oggetti. Su 26 oggetti di rame verificati localmente non resta area scoperta oltre gli antipad propri. Ogni piano conserva un solo contorno. In millimetri quadrati si ottengono le seguenti variazioni.

| Piano | Area persa | Area recuperata | Variazione netta |
|---|---:|---:|---:|
| In1.Cu | 0,110120 | 0,138061 | 0,027941 |
| In4.Cu | 0,110120 | 0,138061 | 0,027941 |

Nuova area scoperta su USB_TX1_N 95abe245 pari a 0,000000 µm². Ricomponendo i contorni del piano In4 si passa da 53615,613136 a 53615,613136 µm² entro l'apertura propria di 93c6bc30.

Nessun tratto, pad o disegno nativo o del selettore interseca le aree perse sui due piani. Il ritorno più vicino a CKE0_B resta 2a5445b9. Le distanze delle altre vie non cambiano.

## Lunghezze e limiti residui

Il [bilancio](budget.json) somma il rame planare per rete, incluse le derivazioni. L'ultima colonna indica la crescita ancora disponibile secondo il rispettivo limite storico. Il trattino indica che il padre non specifica quel limite.

| Rete | Prima mm | Dopo mm | Variazione µm | Residuo µm |
|---|---:|---:|---:|---:|
| GND | 667,802400 | 667,780383 | -22,017 | 145,631 |
| LPDDR4_CKE0_B | 25,429655 | 25,760094 | 330,439 | — |
| LPDDR4_CLKP_B | 1,589652 | 1,887975 | 298,323 | — |

Ricalcolati il ramo NPU e il percorso dati e la derivazione di EMMC_D0. Invariate lunghezze e geometrie rispetto al padre. Ricontrollati anche i percorsi LPDDR4 completati, inclusi DQ15_B e DQ14_A.

## Margini geometrici residui

[Misure di rame e foratura](margini.json), [minimi CAM](cam.json) e [sezioni](sections.json). Le distanze seguenti sono eccedenze sulle regole applicate. 3.020 prove di sezione, 3 rimappate, mantenendo i raggi pregressi. PTH spostati 1, aggiunti 0, fori invariati 1015.

| Controllo | Residuo minimo µm |
|---|---:|
| Pista e rame | 10,225917 |
| Pista e foro | 21,919509 |
| Anelli e rame | 70,719509 |
| Corona oltre 100 µm | 25,000000 |
| Foro e rame | 0,499396 |
| Foro e pad | 15,771184 |
| Foro e foro | 153,738354 |
| Foro e rame dopo Excellon | 0,499396 |
| Foro e pad dopo Excellon | 15,771184 |
| Foro e foro dopo Excellon | 153,738354 |
| Corona oltre 100 µm dopo Excellon | 25,000000 |

Le riserve di G9 e T9 mantengono 11061,734 e 10328,955 µm. Restano 11043,989 µm oltre il raggio del foro superiore. Ricontrollati H8105, le riserve AON, gli ingombri futuri dei rami a 5 V e le prenotazioni per UUID.

I margini geometrici minimi sono submicrometrici. Restano da qualificare tolleranze di fabbricazione, impedenza, ritardi e allineamento al DQS del banco LPDDR4, diafonia, cadute di alimentazione e comportamento termico. Scheda incompleta e non qualificata per la produzione.

Il minimo dopo Excellon è sul contorno del piano di massa attorno a CKE0_B. La distanza residua dal rame del clock al foro CKE è 21,919509 µm. Il rame su F conserva un margine di almeno 10,225917 µm fra le piste cambiate e il rame estraneo.
