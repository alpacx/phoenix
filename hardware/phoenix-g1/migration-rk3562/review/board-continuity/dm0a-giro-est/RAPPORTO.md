# DM0_A da U2.C3 a U1.B7 lungo il lato est di eMMC

**Da 105 a 104 aperture.** Restano 95 reti aperte e 90 avvisi via_dangling. Il percorso usa i due lanci esistenti, passa a nord di G9 e aggira il ramo di alimentazione eMMC su In3. Non aggiunge fori di segnale. Invariati piazzamento, fori meccanici e geometria dei pad.

## Identità e riproduzione

| Riferimento | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 2d96527a76b8c9ceb397bfcc95b943c6c08e4df5 |
| layout-auto-105-21b0ff9e.json | 6a63bb530d27049372943222e5f8701f5104ddd2fd2af1ce280cb6c34faab6c5 |
| Padre dq7a-ovest-k2 | 21b0ff9e8a867fb99723a801c709841131e020527b97c09ec71c80bee0859576 |
| [Azioni in µm](actions.json) | 0fc5940d1ba9dcea43e4f7cefb965424aaac94ac2b541d1513b4fd3d23a8d3df |
| [PCB](phy-joint.kicad_pcb) | 267dc16f5afe9bec9dce1bbaec07fbf03d57933d7a7b8ff202fe22cd180eb1bd |
| [Manifest](manifest.json) | ca360ec3bd01366e106621eb273f21a4846607b2f5aa5648646ff009c6066b22 |
| [Selettore USB](selector.json) | 32e083cfcba6077de855bd084917a0f3b03f322f6f55aff4ca4676592cfe9f9f |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dm0a-giro-est.sh

Il [replay](../replay-dm0a-giro-est.sh) estrae padre, librerie e controlli dai riferimenti storici. Ricostruisce e ricarica PCB e selettore con KiCad 10.0.7. Il PCB salvato, il progetto, le regole e la tabella delle librerie sono confrontati byte per byte. [Verifica nativa](verifica.json) su 2.008 pad, 390 gruppi con rete ridotti a 389, 1.105 coppie conservate e 1.106 totali, 3.352 controlli e altre quattro coppie sul selettore. [Delta DRC](drc-delta.json) calcolato sul padre per tipo, severità, UUID, coordinate e molteplicità. Zero errori, firme aggiunte o spostate. Il selettore ha le stesse firme del candidato e le stesse aperture per rete.

## Rame e firme DRC

Il [percorso ordinato](percorso.json) di LPDDR4_DM0_A è formato da 58 tratti da 76,2 µm fra i due fori esistenti. Resta su In3 per 36,045847 mm. Tratto minimo 190,708 µm e svolta massima 43,700°. Con i due lanci su F lo sviluppo planare è 36,711235 mm.

| Via senza modifiche | Posizione mm | Pad iniziale su F | Pad finali | Contatti finali |
|---|---|---|---|---|
| 3e227285-5d94-4ca1-80ac-056f7ef306d5 | 27,6 · 3,8 | U2.C3 | U2.C3 e U1.B7 | F e In3 |
| 16e15de3-48a3-4595-9dc8-ee3f5b10897d | 39,5 · 13,85 | U1.B7 | U2.C3 e U1.B7 | F e In3 |

Si risolvono soltanto i due avvisi via_dangling in tabella. Identici UUID, rete, posizione, geometria e foratura da 200 µm su diametro 450 µm. KiCad conferma sul PCB e sul selettore due pad e due piste dirette su strati distinti per via. Interrompendo singolarmente ciascuna via o ciascuno dei 58 segmenti si ripristinano esattamente i gruppi di pad del padre. Ricontrollati anche [i tagli ereditati](inherited.json) e [quelli regionali](local.json) su 2.773 insiemi pregressi distinti e 126 oggetti originali modificati. Le prove includono interruzioni contigue sul ramo a 1,8 V e due alimentazioni eMMC, sulle due masse a fianco di A12 e sui raccordi dei nuovi vertici. Tutto il rame preesistente conserva i propri UUID.

## Ritorni

346 vie GND comuni a In1 e In4. Fra le distanze dalle vie di segnale o alimentazione alla via comune più vicina, 622 restano invariate e 17 diminuiscono. Verificato anche il selettore con i suoi ritorni specifici.

| Via | Rete | GND prima mm | GND dopo mm | Via di ritorno |
|---|---|---:|---:|---|
| 1bb9eb94 | LPDDR4_A1_A | 0,670820 | 0,575781 | 693eb4c1 |
| 27b0e44d | EMMC_CLK | 1,054751 | 0,769761 | 64e19157 |
| 2cbaea33 | LPDDR4_CLKN_A | 0,854400 | 0,592447 | fcd49475 |
| 468f9b90 | LPDDR4_DQ7_A | 1,173414 | 1,146058 | 281d4f37 |
| 4c919376 | LPDDR4_DQ2_A | 1,546165 | 1,501767 | 6ff57267 |
| 61a418c3 | LPDDR4_CLKN_B | 1,680774 | 1,145728 | fcd49475 |
| 83b571a0 | EMMC_IO_1V8 | 1,364734 | 1,308193 | 0afd9ac4 |
| 8574f52a | EMMC_D0 | 0,680074 | 0,651007 | 826f86d8 |
| 8b68e721 | LPDDR4_CS0N_B | 1,969296 | 1,913581 | fcd49475 |
| a741c3bd | LPDDR4_CLKP_A | 1,231107 | 0,576275 | fcd49475 |
| a9a2845b | +1V8_SYS | 0,766893 | 0,763849 | 369afd5e |
| c39c2f4f | LPDDR4_A0_B | 1,715554 | 1,306060 | fcd49475 |
| c4a4510d | EMMC_RESET_N | 1,408013 | 1,404607 | 0830b420 |
| ce59aa49 | LPDDR4_CS0N_A | 0,824621 | 0,821903 | 693eb4c1 |
| e5ca278b | LPDDR4_DQ6_A | 0,905055 | 0,902172 | 369afd5e |
| e8e760e8 | LPDDR4_A0_A | 1,281601 | 1,177040 | 693eb4c1 |
| ebbba18d | EXP_GPIO2 | 1,140302 | 1,046904 | fcd49475 |

Le [proiezioni](projection.json) native e con selettore coincidono su 3.791 oggetti. Su 179 oggetti di rame verificati localmente non resta area scoperta oltre gli antipad propri. Ogni piano conserva un solo contorno. In millimetri quadrati si ottengono le seguenti variazioni.

| Piano | Area persa | Area recuperata | Variazione netta |
|---|---:|---:|---:|
| In1.Cu | 0,521455 | 0,699364 | 0,177909 |
| In4.Cu | 0,521455 | 0,699364 | 0,177909 |

Nuova area scoperta su USB_TX1_N 95abe245 pari a 0,000000 µm². Ricomponendo i contorni del piano In4 si passa da 53615,611587 a 53615,611587 µm² entro l'apertura propria di 93c6bc30.

Nuova via 64e19157-9ea3-559c-adbe-fd08ba602f79 di GND a 42,486 · 10,806 mm con contatti su In1.Cu e In4.Cu.

Nuova via 6ff57267-f678-5df0-bfba-e34654731fc1 di GND a 36,808 · 2,152 mm con contatti su In1.Cu e In4.Cu.

Le due cuciture da 450/200 µm sono indipendenti. Le vie preesistenti spostate conservano i contatti diretti su tutti gli strati, compresi i raccordi su tratti suddivisi. La via a9a2845b di +1V8_SYS conserva F, In3 e B. Tolti solo gli anelli interni privi di contatti. La derivazione di massa di U1.A12 collega su F i fori 3a3b9432 e 693eb4c1. Sull'anello del secondo la sovrapposizione radiale cresce da 25,000 a 82,703 µm. I due fori appartengono alla massa di U4.69 sul nativo e sul selettore.

La differenza booleana dei piani genera un ritaglio di 0,010056 µm² sul bordo dell'apertura di +3V3_SYS presso 1e1d0855 su In2. La via e370d732 e la pista sono immobili. Le due superfici senza riferimento, calcolate indipendentemente sul padre e sul candidato, hanno differenza vuota in entrambe le direzioni e sono contenute nell'antipad proprio. Non ci sono altre intersezioni del rame invariato con le aree perse. Nessuna deroga al confronto USB.

## Lunghezze e limiti residui

Il [bilancio](budget.json) somma il rame planare per rete, incluse le derivazioni. L'ultima colonna indica la crescita ancora disponibile secondo il rispettivo limite storico. Il trattino indica che il padre non specifica quel limite.

| Rete | Prima mm | Dopo mm | Variazione µm | Residuo µm |
|---|---:|---:|---:|---:|
| +1V8_SYS | 110,065559 | 110,049185 | -16,374 | 835,462 |
| EMMC_3V3 | 23,689068 | 23,643020 | -46,048 | 125,863 |
| EMMC_IO_1V8 | 57,647187 | 57,554402 | -92,785 | 721,820 |
| EMMC_RESET_N | 11,822219 | 11,811523 | -10,696 | 14,381 |
| EXP_GPIO1 | 105,043289 | 104,948644 | -94,645 | 1296,333 |
| EXP_GPIO2 | 52,718893 | 52,716769 | -2,124 | 9,562 |
| GND | 667,771280 | 667,700102 | -71,178 | 225,912 |
| LPDDR4_CKE0_B | 25,760094 | 25,765944 | 5,850 | — |
| LPDDR4_CS0N_A | 33,191874 | 33,036178 | -155,696 | — |
| LPDDR4_DM0_A | 0,665388 | 36,711235 | 36045,847 | — |
| LPDDR4_DQ14_A | 28,902451 | 28,898493 | -3,958 | — |
| LPDDR4_DQ2_A | 34,872440 | 34,814303 | -58,137 | — |
| LPDDR4_DQ6_A | 24,327606 | 24,426816 | 99,210 | — |
| LPDDR4_DQ8_A | 27,868554 | 27,862000 | -6,554 | — |

I limiti geometrici ripresi dalle prove precedenti sono verificati anche sui percorsi completi, comprendenti i lanci. Per DM0_A il controllo locale usa 37 mm come soglia di questa variante. La tabella riporta il residuo in µm. Non è un budget di ritardo.

| Rete | Residuo µm |
|---|---:|
| LPDDR4_CKE0_B | 4,056 |
| LPDDR4_CLKP_B | 12,025 |
| LPDDR4_DM0_A | 288,765 |
| LPDDR4_DQ14_A | 101,507 |
| LPDDR4_DQ15_B | 108,200 |
| LPDDR4_DQ2_A | 65,697 |
| LPDDR4_DQ6_A | 73,184 |
| LPDDR4_DQ7_A | 218,534 |
| LPDDR4_DQ8_A | 8,441 |

La T sul ramo EMMC_IO_1V8 è verificata isolando il tratto 0b0dfff1 dal foro 83b571a0. Resta il contatto attraverso 58bfd875, anche nella prova di erosione a 70 µm. Per le prove di sezione sui contatti si usano poligoni interni con approssimazione di 25 nm. Gli intervalli seguenti delimitano il raggio di erosione rilevato sui soli oggetti del percorso.

| Collegamento | Prima µm | Dopo µm |
|---|---:|---:|
| U2.C12 verso 369afd5e | 141,4352–141,4358 | 142,3782–142,3788 |
| C8003.2 verso 369afd5e | 149,9760–149,9765 | 149,9811–149,9817 |
| U2.C12 e C8003.2 verso 369afd5e | 141,4352–141,4358 | 142,3782–142,3788 |
| C8002.2 verso 826f86d8 | 99,9762–99,9767 | 99,9750–99,9756 |
| C8008.2 verso 0830b420 | 99,9762–99,9767 | 99,9762–99,9767 |
| C442.2 verso 0830b420 | 199,9735–199,9741 | 199,9735–199,9741 |
| 0b0dfff1 verso 83b571a0 | 70,1202–70,1208 | 73,5924–73,5929 |
| C8005.1 e R8003.1 verso C8006.1 | 99,9990–99,9996 | 99,9990–99,9996 |
| R8003.2 verso c4a4510d | 99,9750–99,9756 | 99,9750–99,9756 |
| U1.A12 verso 3a3b9432 | 97,5683–97,5689 | 99,9750–99,9756 |

Il ramo principale di +1V8_SYS conserva 500 µm su In3. La T coperta dal tronco su 97022549 è verificata fino alla via includendo il tronco nella prova a 249 µm di erosione. Verifiche analoghe sulla linea da 500 µm di EMMC_3V3 tra 41f7a8d7 e d3fe68f2 e su EMMC_IO_1V8 fra 83b571a0 e 02a73002. Per ogni rete la somma sulle sole piste interessate è stimata a 20 °C, rame esterno 35 µm e interno 15,2 µm. La somma non rappresenta una misura di resistenza equivalente fra due nodi.

| Rete | Prima mΩ | Dopo mΩ |
|---|---:|---:|
| +1V8_SYS | 9,596130 | 9,569060 |
| EMMC_3V3 | 9,847591 | 9,743135 |
| EMMC_IO_1V8 | 31,412585 | 31,070452 |
| GND | 13,851341 | 13,502406 |

Ricontrollati CS0N_A da U2.H4 a U1.B11, DQ2_A sui tre strati, DQ6_A, DQ8_A, DQ14_A e CKE0_B. Invariati i due lanci di CS0N_A. Ricontrollati anche DQ7_A, DQ15_B, il collegamento C14–C15, l'accesso a CLKP_B, EMMC_D0 con il suo pull-up e i 35 tratti del ponte NPU a C1623. Il ponte conserva 54,533 µm sul limite di 30,4 mm. La differenza planare fra DM0_A e DQ6_A è 12,284419 mm. La lunghezza da sola non certifica la temporizzazione.

## Margini geometrici residui

[Misure di rame e foratura](margini.json), [minimi CAM](cam.json) e [sezioni](sections.json). Le distanze seguenti sono eccedenze sulle regole applicate. 3.313 prove di sezione, 75 rimappate, mantenendo i raggi pregressi. PTH spostati 11, aggiunti 2, fori invariati 1008.

| Controllo | Residuo minimo µm |
|---|---:|
| Pista e rame | 0,480292 |
| Pista e foro | 0,519342 |
| Anelli e rame | 0,499715 |
| Corona oltre 100 µm | 25,000000 |
| Foro e rame | 0,499396 |
| Foro e pad | 4,905932 |
| Foro e foro | 37,987705 |
| Foro e rame dopo Excellon | 0,499396 |
| Foro e pad dopo Excellon | 4,905932 |
| Foro e foro dopo Excellon | 37,987705 |
| Corona oltre 100 µm dopo Excellon | 25,000000 |

Le riserve di G9 e T9 mantengono 850,188 e 1246,958 µm. Restano 2224,557 µm oltre il raggio del foro superiore. Ricontrollati H8105, le riserve AON, gli ingombri futuri dei rami a 5 V e le prenotazioni per UUID.

I margini geometrici minimi sono submicrometrici. Restano da qualificare tolleranze di fabbricazione, impedenza, ritardi e allineamento al DQS del banco LPDDR4, diafonia, cadute di alimentazione e comportamento termico. Scheda incompleta e non qualificata per la produzione.
