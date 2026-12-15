# DQ15_B da U2.AA9 a U1.B25

**Da 109 a 108 aperture su 98 reti.** Sulla copia del padre ufficiale la sola fusione è fra i due pad di LPDDR4_DQ15_B. Rimangono 95 avvisi via_dangling. Il passaggio sale da sud su In3 a ovest di EMMC_D0, attraversa su In2 la strozzatura fra +3V3_IO e D0 e gira a nord di +1V8_SYS. La transizione dopo il ramo di EXP_GPIO2 consente la discesa su In3. Nessun oggetto del padre eliminato.

## Identità e riproduzione

| Riferimento | Commit o SHA-256 |
|---|---|
| origin/hardware alla lettura del README | 56bdb938c55a6a4f67705a13d33d1828d8e515a9 |
| layout-auto-109-07491394.json | 710d4eca51b1265a1566976fc3a45964862671f7bf45aa5ee47307e5398f7846 |
| Padre a4-ansa-sud | 074913943df1e7b23d6dd740233b182708051cfad8747e38b7b10206b66eca3c |
| [Azioni in µm](actions.json) | 3fe9c932d2cd0258b9a8db272d069850834d1077b12e400a794ffd0b3fc65958 |
| [PCB](phy-joint.kicad_pcb) | 2ace86d3b5b68333626a96408f884f50c66b41a3f33cb8dcd2c603f22d10bf2f |
| [Manifest](manifest.json) | 9cffbe040b898e6100c6fba93bea0d0fcd6de5edf60049ad157f91bdb496073f |
| [Selettore USB](selector.json) | 9a4886fc6c2c6ec20c2a2da2b3d491a3a33d4609241ee8ff2887a51df741305d |

Dalla radice del worktree, con TMPDIR impostata e il runtime KiCad del server, eseguire

    PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq15b-ponte-nord.sh

Il [replay](../replay-dq15b-ponte-nord.sh) estrae padre, librerie e controlli dai riferimenti storici. Ricostruisce e ricarica PCB e selettore con KiCad 10.0.7. Il PCB salvato, il progetto, le regole e la tabella delle librerie sono confrontati byte per byte. I due punti di serigrafia dei footprint inclinati restano identici al padre. [Controllo nativo](verifica.json) su 2.008 pad, 394 gruppi con rete ridotti a 393, 1.101 coppie conservate e una aggiunta, 3.328 verifiche più quattro coppie sul selettore. [Delta DRC](drc-delta.json) calcolato sul padre per tipo, severità, UUID, coordinate e molteplicità. Zero errori, firme aggiunte o spostate. Il selettore conserva le stesse firme del candidato e le stesse aperture per rete.

## Collegamento e ritorni

| Via nell'ordine di percorrenza | Centro XY mm | Strati connessi | GND comune mm |
|---|---|---|---:|
| 1b797b8b-cf9e-4273-80f5-8486319afdc4 | 31,6 · 14,85 | F e In3 | 1,300000 |
| 26b80793-d015-5811-8281-1e4dd1b53ab3 | 33,676 · 16,970862 | In3 e In2 | 0,710396 |
| 470707a9-4433-5bdc-9c18-f57305bed8f5 | 49,762 · 8,067 | In3 e In2 | 1,899403 |
| 9bec51ff-e8b5-44e3-bf2e-97d28dee2dda | 48,25 · 12,7 | F e In3 | 1,039286 |

Solo la prima e l'ultima via perdono l'avviso. Per ciascuna la rete, il centro, il tipo, la pila, la geometria su ogni strato, il diametro 450 µm, il foro 200 µm e le modalità degli anelli coincidono con il padre. Prima connesse solo su F, ora GetConnectedTracks e IsConnectedOnLayer trovano anche In3. GetConnectedItems trova per entrambe U2.AA9 e U1.B25, anche con USB. Le due vie intermedie sono PTH 450/200 µm con anelli funzionali su In2 e In3. Verificata la presenza dei due pad su ciascuna via nuova.

Il [percorso](percorso.json) segue 32 tratti di 76,2 µm fra le vie, 29,412412 mm con svolta massima di 32,379° e tratto minimo di 376,247 µm. Totale 31,333022 mm inclusi gli accessi su F. Lunghezze planari, escluse le parti verticali dei barili. Il taglio indipendente di ciascun segmento o di una delle quattro vie ripristina la partizione precedente. I [tagli ereditati](inherited.json) e [locali](local.json) coprono 2.448 insiemi distinti pregressi e 102 originali modificati, oltre ai gruppi e ai controlli del PHY. Verificate anche le due estensioni GND, il gomito +1V8_SYS e il raccordo all'inizio di b7c237d7, sia separatamente dagli originali adiacenti sia con il gruppo +3V3_IO.

Restano 341 vie GND comuni ai piani In1 e In4. Delle 634 distanze pregresse da un foro di segnale o alimentazione alla via comune più vicina, 625 rimangono invariate e nove diminuiscono. Ripetuto il confronto sul selettore, inclusi i suoi ritorni specifici. Le [proiezioni](projection.json) native e con selettore coincidono su 3533 oggetti. Sui 132 tratti e due pad interessati non resta area scoperta oltre gli antipad propri. Per ciascun piano il riempimento perde 0,818216 mm² e ne recupera 0,072151. Le coperture perse su U2.U12 e sul tratto b61e6480 restano interamente dentro il singolo antipad della via +1V8_SYS b2c28fe8.

Su USB_TX1_N 95abe245 via, pista e maschera locale di riferimento sono state ricontrollate anche senza intersezioni con la perdita del piano. Area nuova nel ritaglio diretto 0,000000 µm². Ricomponendo i contorni di In4 si passa da 53615,625903 a 53615,613136 µm² dentro la stessa apertura di 93c6bc30. I vertici di suddivisione della faccia differiscono di al massimo 0,439486 nm dal lato ideale.

## Reti interessate

[Bilancio](budget.json) su tutte le reti con limite ereditato. Le lunghezze sommano il rame su tutti gli strati della rete, comprese le derivazioni. L'ultima colonna riporta la crescita ancora disponibile secondo il rispettivo limite storico. Il trattino indica che manca un limite cumulativo nel padre.

| Rete | Prima mm | Dopo mm | Variazione µm | Residuo µm |
|---|---:|---:|---:|---:|
| +1V8_SYS | 109,971096 | 110,018369 | 47,273 | 866,278 |
| +3V3_IO | 298,111008 | 298,116334 | 5,326 | 82,454 |
| EMMC_D0 | 35,461960 | 35,392623 | -69,337 | 86,102 |
| EMMC_IO_1V8 | 57,653309 | 57,645317 | -7,992 | 630,905 |
| EXP_GPIO1 | 104,871289 | 104,861902 | -9,387 | 1383,075 |
| EXP_GPIO2 | 52,689297 | 52,679042 | -10,255 | 47,289 |
| EXP_GPIO3 | 46,665513 | 46,661356 | -4,157 | 139,153 |
| GND | 667,742034 | 667,756876 | 14,842 | 169,138 |
| LPDDR4_A0_A | 19,640521 | 19,647190 | 6,669 | — |
| LPDDR4_A1_A | 18,542980 | 18,548014 | 5,034 | 16,829 |
| LPDDR4_DQ15_B | 1,920610 | 31,333022 | 29412,412 | — |
| RESET_N | 162,007694 | 161,968244 | -39,450 | 252,628 |
| VDD_NPU | 67,798045 | 67,802575 | 4,530 | 9,470 |

Il ramo eMMC D0 fra U1 e U8001 scende da 20,666340 a 20,665920 mm. La derivazione verso R8001 scende da 14,795620 a 14,726703 mm, svolta massima su In2 di 44,616°. Il tratto terminale al centro di A3 è invariato. EMMC_CLK, SOC_EMMC_CLK, i clock LPDDR4 e il ramo da 600 µm a f7b8a71e restano fermi. Le due linee di indirizzo A0_A e A1_A conservano ordine, cambi lato e larghezze. Ricontrollati anche A4_B, A5_B, CKE0_B e RESETN.

C1623 si sposta da 32 · 17 a 31,871539 · 16,910194 mm, sempre su B a 180°. La continuità del ramo NPU da C434.1 a C1623.1 è verificata sui sei tratti fra i cambi di strato, con 35 piste e cinque PTH. Il ponte misura 30,344792 mm e resta 55,208 µm sotto i 30,4 mm adottati. La crescita totale VDD_NPU è anche sotto i 14 µm consentiti. Nel modello resistivo del ponte, 63,772 mΩ a 20 °C e 80,063 mΩ a 85 °C con sezione nominale e metallizzazione di 20 µm. A 85 °C con larghezza efficace 80% e metallizzazione di 15 µm si stimano 101,511 mΩ. Stime con rame esterno 35 µm e interno 15,2 µm, barili da 1,6 mm, resistività 17,24 nΩ m e coefficiente 0,00393/°C. Restano aperti il feedback VDD_NPU_COM e altre reti di alimentazione.

## Margini geometrici residui

[Misure di rame e foratura](margini.json), [minimi CAM](cam.json) e [sezioni](sections.json). Le distanze seguenti sono eccedenze sulle regole applicate. Le 2.865 prove di sezione conservano i raggi pregressi e rimappano 110 sezioni coinvolte. Sei PTH trasferiti e due nuovi, tutti gli altri fori invariati.

| Controllo | Residuo minimo µm |
|---|---:|
| Pista e rame | 0,486164 |
| Pista e foro | 0,495274 |
| Pad e rame | 0,539000 |
| Pad e foro | 4,461000 |
| Anelli e rame | 0,499400 |
| Corona oltre 100 µm | 25,000000 |
| Foro e rame | 0,495274 |
| Foro e pad | 0,800359 |
| Foro e foro | 139,840466 |
| Foro e rame dopo Excellon | 0,362000 |
| Foro e pad dopo Excellon | 0,800359 |
| Foro e foro dopo Excellon | 139,903382 |
| Corona oltre 100 µm dopo Excellon | 24,862000 |
| Courtyard C1623 e C1674 | 30,194000 |

Il foro ovest di DQ15_B è esportato a y 16,971 mm, 0,138 µm oltre il centro CAD. Il residuo di 0,362 µm è il minimo dopo arrotondamento. Le riserve di G9 e T9 mantengono 1806,698 e 495,783 µm. Restano 1750,578 µm oltre il raggio del foro superiore. Ricontrollati H8105, le riserve AON, gli ingombri futuri dei rami a 5 V e le prenotazioni per UUID.

I margini geometrici minimi sono submicrometrici. Restano da qualificare tolleranze di fabbricazione, impedenza, ritardi e allineamento al DQS del banco LPDDR4, diafonia, cadute di alimentazione e comportamento termico. Scheda incompleta e non qualificata per la produzione.
