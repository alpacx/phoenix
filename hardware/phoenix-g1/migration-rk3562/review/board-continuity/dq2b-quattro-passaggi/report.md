# LPDDR4_DQ2_B fra U1.A20 e U2.V2

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq2b-quattro-passaggi.sh`. Commit 579d9116e0231eeb680cd7bff252e9955661aee8, layout-auto-100-645a0f3f.json. SHA-256 manifest d9c7884a6bdb79c23ef7f21e03e67955a5c749c454e9a0b6e4c808757f37dfb6. PCB padre 645a0f3f1931322e9ec2cb5f8206b2db23545049910c033b1a01d0c6c61de106.

Candidato 2ceee96c463399b8b83b9f784b00d0925dfc2ac72d113468245a1cbdce5c1fab. Restano 99 aperture su 91 reti. Ricaricati i 2.008 pad in KiCad 10.0.7, unica unione da 385 a 384 gruppi. 1.110 coppie pregresse più la nuova, 3.361 controlli inclusi CS0, DQ5_A, A0_B, A1_B e la massa di A16. Conservati progetto, librerie, regole, componenti, clock eMMC e finestra M6.

## DRC, selettore e tagli

Confronto per tipo, gravità, UUID, coordinate e molteplicità. Nessuna firma aggiunta o spostata. Risolti solo i seguenti via_dangling di DQ2_B. Identità, posizione, rete, geometria e anelli di entrambe invariati. KiCad raggiunge da ciascuna U1.A20 e U2.V2, con contatti diretti su F.Cu e In3.Cu nel layout e nella sovrapposizione USB. Prove in verifica.json e drc-delta.json.

- ec504dc0-5033-40b1-be72-99bce42b1e94 a (26,800 12,900) mm, ritorno a 0,711758 mm.
- 0712077c-a820-46ef-b75c-3875fc30db98 a (46,100 13,350) mm, ritorno a 0,621885 mm.

Il selettore conserva tutte le 82 firme residue, le 1.111 coppie e le quattro USB. Il delta fisico del selettore coincide con quello della sovrapposizione rigenerata sul padre, inclusa CC_OUT2_N. Confermate le 3.988 proiezioni nelle due configurazioni e i vertici TX1_N.

Ripetuti 3.189 tagli distinti precedenti. Confrontati anche i tagli dei 14 oggetti esistenti ritoccati, dei segmenti di EXP_GPIO2 e del percorso di A16. Ciascuno dei 27 nuovi elementi DQ2_B e ciascuna delle due vie recuperate, tolti singolarmente, ripristinano esattamente i gruppi di pad del padre. 3.597 verifiche di sezione a larghezza effettiva.

## Percorso e margini residui

Da V2 la nuova linea percorre In3, In2, In3, B e In3 a 76,2 µm fra i lanci esistenti. Quattro PTH aggiuntive 450/200 µm con ritorni a 0,700309, 1,760706, 0,628230 e 1,036410 mm. In1 e In4 con un contorno ciascuno, 348 vie di massa comuni. Per ciascun piano 1,624213 mm² tolti e 0,456789 mm² recuperati. Nessun peggioramento delle distanze di ritorno né della copertura oltre gli antipad locali.

A0_B e A1_B sul bordo nord misurano ora 52,808643 e 42,929444 mm. Sul lato est la via DQ15_B si sposta a (49,854 8,112) mm con ritorno a 1,871590 mm. Lunghezza 31,479655 mm, residuo 20,345 µm sui 31,5 mm. La via EMMC_3V3 da 650/300 µm passa a (48,836 7,340) mm mantenendo i contatti In3 e B, con i soli anelli attivi e ritorno a 2,022930 mm. Il ramo si accorcia di 235,434 µm e EXP_GPIO2 di 147,818 µm. Residui rispettivamente 408,436 e 157,380 µm. CKE0_A invariata. Restano 51,181 µm sui 30,4 mm NPU.

Minimi in µm da cam.json e guard.json. Pista e anelli verso rame 5,348318, pista verso foro 14,9, foro verso piazzola 20,732632, foro verso foro 178,230053 e anello oltre 100 pari a 25. Foro verso piano 0,499396 oltre i 250 µm anche nel tracciato. Riserve G9 e T9 a oltre 3,475 e 2,275 mm. H8103 e H8104 con 51,405 e 22,9 µm residui. Bordo nord 43,9 µm oltre i 250.

DQ2_B misura 54,189566 mm di piste inclusi i lanci ed esclusi i sei barilotti. Da qualificare ritardi e skew del byte, integrità del segnale e processo di fabbricazione, in particolare la riserva CAM submicrometrica.
