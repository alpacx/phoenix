# THERMAL_SHUTDOWN fra U1.1R13 e R1507

Il PCB ricaricato passa da 142 a **141 aperture su 128 reti**. La sola fusione fra le 427 isole originarie è U1.1R13 con R1507.1. R1507.2 conserva i sei contatti del reset, inclusi U16.2 e U4.67. La sfera U1.1P12 di RESET_N resta isolata.

## Origine e riproduzione

Padre di registro `c938911a9d44656a1e2ccc1ae336123ab4e5d240`, `layout-auto-142-84aee66a.json` con SHA-256 `98e1fc125a2b3c65310f660119744095f0807ae890098b3884fc926023bfe6b8`. PCB padre `84aee66ae4413fbbec0c6311e690a5c7d10ecb7fc45c45580e2a9404d5e666b1`. Candidato `cfc2195f5ce9f4d7344f2a574d3069ae433c9d922db8eeca72b554a3544e42b6`.

Da `review/board-continuity` eseguire `PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash replay-shutdown-r13.sh`. Il replay ricostruisce da quel commit in TMPDIR, con riempimento, salvataggio e ricarica. Le modifiche sono identificate in [route.json](route.json) e [margini.json](margini.json) per UUID e geometria, comprese 40 eliminazioni, 29 variazioni e 89 aggiunte. Progetto, librerie di impronte e regole conservati. Nessuna interferenza con i 106 identificatori riservati controllati e le finestre AON, U2 e H8105.

## Percorso

R1507 passa dal fronte (31,100 · 18,200) al retro (44,280 · 32,225), orientazione 180°. R13 esce a (46,320 · 25,012) con foro 0,20 e piazzola 0,45 mm. La pista da 200 µm prosegue a est di C1615 e C1613 e raggiunge R1507.1 a sud di C1613. Lunghezza planare complessiva 9,22829 mm. RESET_N rientra in In2 alla via (42,243 · 31,130). Il ramo nuovo sostituisce il raccordo frontale identificato da `d0bb45ba`.

Il foro DEBUG_TX passa a (45,670 · 25,053). Il fascio su In3 conserva SPI, EXP_I2C_SCL e PMIC_SDA a 200 µm, +3V3_PMU a 350 µm e VDDA_0V9 a 300 µm. Su In2 la biforcazione di +1V1_LPDDR4 mantiene 1.400, 940 e 900 µm. WIFI_HOST_WAKE e PHY_TXD1 conservano 200 µm. Su B, C1606 e C1625 lasciano spazio al foro, VDD_CPU conserva 800 µm e VDD_LOGIC 300 µm. C1682 arretra di 63 µm mantenendo USB_AVDD_1V8 a 300 µm. Il rame dati USB resta invariato.

## Verifiche e limiti

[Verifica](verifica.json) su 2.008 piazzole, 1.069 coppie e 1.086 controlli. Dodici tagli separati, uno per ciascun tratto o foro di THERMAL_SHUTDOWN, ripristinano ogni volta la partizione iniziale. Il [delta DRC](drc-delta.json) riporta 31 vecchie indicazioni di apertura sostituite da 30, con una sola diminuzione per rete. Le 121 violazioni pregresse hanno gli stessi UUID e coordinate. L’[overlay USB](selector.json) ripete i quattro collegamenti, le firme e i saldi per rete.

[Vincoli](vincoli.json) con 37 verifiche di sezione per erosione. R13 e i due rami del reset superano 99 µm. Tra U1.AG15 e la via di massa il raggio intero ancora continuo passa da 86 a 95 µm dopo il lieve spostamento del lancio SPI. Il corpo della pista tiene 99 µm. Il collo di CLK sul fronte conserva la larghezza preesistente di 76,2 µm.

| Margine minimo sul rame interessato | Residuo in µm |
|---|---:|
| Pista verso rame altrui | 1,339871 |
| Pista verso foro | 5,063418 |
| Piazzola SMD verso rame altrui | 6,179125 |
| Piazzola SMD spostata verso foro | 7,000000 |
| Corona via verso rame | 0,499748 |
| Foro via verso rame | 0,499396 |
| Foro via verso piazzola | 3,235298 |
| Foro verso foro | 7,551090 |
| Anello oltre 100 µm | 25 |
| Courtyard di C1606 e C1625 | 7,776720 |

In1 e In4 restano ciascuno un poligono con perdita di circa 0,910886 mm² e recupero di 0,137491 mm². Nessuna area scoperta oltre gli antipad locali sul nuovo collegamento, sul reset o sui tratti interni cambiati. Su DEBUG_TX restano 0,32615 µm². Sul tratto preesistente ETH_MDC `f3a79e5d` la proiezione complessiva senza piano passa da 85.197,044 a 85.220,203 µm². La sola intersezione con la perdita del piano misura 23,22 µm².

Vie di massa comuni da 320 a 321 grazie alla cucitura (41,225 · 23,570). Distanze fra assi per il ritorno immediato in mm, THERMAL_SHUTDOWN 0,815 e RESET_N 0,732. VCCA1V8_IMAGE migliora da 1,963 a 1,691 e EXP_I2C_SCL da 1,820 a 1,814. Su 567 vie non GND pregresse l’unico aumento riguarda DEBUG_TX da 0,899 a 1,462, verso la stessa via `862f19d9`.

I residui sono geometrici, alcuni inferiori a 1 µm. Restano da qualificare tolleranze CAM e di assemblaggio, continuità del riferimento a frequenza, cadute sui rail, integrità dei segnali e funzionamento elettrico di reset e protezione termica.
