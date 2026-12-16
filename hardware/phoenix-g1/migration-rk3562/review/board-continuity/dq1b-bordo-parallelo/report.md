# LPDDR4_DQ1_B fra U1.B20 e U2.Y2

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq1b-bordo-parallelo.sh`. Commit 58de10ceba24be4ca24e3945789acfed61137ac1, layout-auto-99-2ceee96c.json. SHA-256 manifest c9abf52f8f56c3eb78b00b49666411bca58454eaac2ff47cb083ecbb5fc551a9. PCB padre 2ceee96c463399b8b83b9f784b00d0925dfc2ac72d113468245a1cbdce5c1fab.

Candidato 04ad506d8752e190da08f1ead58aeda3327d0a8283182eb17d8d4104a553402e. Restano 98 aperture su 90 reti. KiCad 10.0.7 ricarica 2.008 pad con una sola fusione, da 384 a 383 gruppi. 1.111 coppie pregresse più la nuova, 3.363 controlli inclusi CS0, DQ5_A, A0_B, A1_B, A16 e DQ2_B. Componenti, regole, librerie, clock eMMC e finestra M6 conservati.

## DRC, selettore e tagli

Nessuna firma aggiunta o spostata per UUID, posizione, tipo, gravità e molteplicità. Rimosse soltanto due via_dangling di DQ1_B. Entrambe conservano UUID, rete, posizione, diametro, foro, estensione e anelli. Le prove in verifica.json e drc-delta.json attestano i due pad U1.B20 e U2.Y2 e i contatti diretti su F.Cu e In3.Cu, anche sul selettore rigenerato.

- 34c47fed-acae-410b-a697-dfdfbdfb08cc a (26,800 14,200) mm, ritorno a 0,592115 mm.
- 4e096641-af01-4f0c-9f20-f28a30abf226 a (45,500 13,500) mm, ritorno a 1,189723 mm.

Il selettore conserva le 80 firme del candidato e le quattro coppie USB. Delta degli oggetti identico a quello della sovrapposizione sul padre e medesima aggiunta di 0,906973 mm di pista GND. Confermate le 4.033 proiezioni e i vertici TX1_N. In1 e In4 con un solo contorno e 348 PTH di ritorno comuni. Per ciascun piano 1,441768 mm² tolti e 1,386155 mm² recuperati. Nessun aumento delle distanze pregresse o di area scoperta oltre gli antipad locali.

Ripetuti 3.199 tagli distinti, oltre alle prove sui 48 oggetti modificati e sui tratti di DQ2_B. Togliendo singolarmente ciascuno dei 29 nuovi oggetti DQ1_B e le due vie risolte si ritrovano esattamente i gruppi di pad del padre. 3.678 verifiche di sezione. Controllate anche le due primitive Gerber sovrapposte corrispondenti a 1af35fe5 ed e84b7e0e da 500 µm su In2, già coincidenti nel padre.

## Geometria e margini residui

Da Y2 la nuova linea percorre In3, B e In3 a 76,2 µm fra i lanci. Nuove PTH 450/200 µm a (24,765 1,632) e (46,772 4,372) mm con ritorni a 0,711512 e 0,628385 mm. Il corridoio impiega anche lo spostamento dei fori 27d7c273 e 34ccd1f6 di +1V1_LPDDR4, 55876f25 di DQ2_B, d3fe68f2 di EMMC_3V3 e abe4df4d e f37f59da di GND. Stessi diametri, fori e strati effettivi di contatto. Rimossi solo anelli inattivi su 307a9565, 37c35520, abe4df4d, c4a45bf9 e f37f59da.

DQ1_B misura 62,970502 mm di piste contro 54,329875 di DQ2_B. Scarto 8,640627 mm esclusi i barilotti, quattro contro sei. A0_B e A1_B misurano 52,736767 e 42,964458 mm. DQ15_B invariata, residuo di 20,345 µm sui 31,5 mm. CKE0_A invariata. Restano 51,181 µm sui 30,4 mm NPU. Residui di crescita in µm per +1V1_LPDDR4 803,597, +1V8_SYS 747,659, GND 316,724, EMMC_3V3 760,332, EMMC_IO_1V8 518,173 ed EXP_GPIO2 493,923.

Minimi in µm da cam.json e guard.json. Pista verso rame 2,375578, pista verso foro 11,9, anello verso rame 5,877171, foro verso piazzola 45,798161, foro verso foro 135,533944 e anello oltre 100 pari a 25. Foro verso piano 0,499396 oltre i 250 µm anche nel tracciato. Riserve G9 e T9 a oltre 3,662 e 2,735 mm. H8103 e H8104 con 831,688 e 22,054 µm residui. Bordo nord 7,9 µm oltre i 250.

Da qualificare ritardi e skew del byte, integrità del segnale, capacità delle alimentazioni e processo di fabbricazione. Priorità CAM al margine submicrometrico e al bordo nord.
