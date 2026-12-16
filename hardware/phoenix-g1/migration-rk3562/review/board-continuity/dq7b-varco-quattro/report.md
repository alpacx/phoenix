# LPDDR4_DQ7_B fra U1.A22 e U2.AA4

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq7b-varco-quattro.sh`. Commit ad9e5c1c1ead44b49a772f172e00405de8377b99, layout-auto-98-04ad506d.json. SHA-256 manifest 4659ae78eaa100de5cde9f1a3b84150f8831f81fcacac23f1727156faec0a530. PCB padre 04ad506d8752e190da08f1ead58aeda3327d0a8283182eb17d8d4104a553402e.

PCB c0a938d126e385828e3369c3f4cd78c87100419904a11204bbc8414b7f4be813. KiCad ha ricaricato 2.008 pad, 12.952 piste e vie. Conservate 1.112 coppie incluse CS0, A16, DQ2_B e DQ1_B, aggiunta una. Unica fusione da 383 a 382 gruppi. 97 aperture su 89 reti.

Le 78 firme DRC residue coincidono per tipo, severità, oggetti, posizioni e molteplicità su PCB e selettore. Uniche due rimozioni via_dangling su LPDDR4_DQ7_B, senza spostare né modificare le vie. Verifiche per UUID in verifica.json e drc-delta.json. KiCad trova su ciascuna U1.A22 e U2.AA4, pista diretta su F e nuova pista diretta su In3. Interrompendo una qualunque delle cinque vie del percorso si riottengono i gruppi del padre.

- 6fd70686-6635-4fa7-b1b4-f14fd3293816 a (47,000 13,350) mm, ritorno a 0,657070 mm.
- a003725a-eeb6-4f96-bfee-8b5d28e9ce78 a (28,400 14,850) mm, ritorno a 0,868959 mm.

Controllati il medesimo delta del selettore rispetto al suo padre, le quattro coppie USB, i vertici TX1_N e le 4.056 proiezioni. 348 PTH di ritorno comuni, un contorno per piano In1 e In4. Su ciascuno 1,193331 mm² tolti e 0,028836 mm² recuperati. Nessun aumento delle distanze pregresse o di area scoperta oltre gli antipad locali. Ripetuti 3.250 tagli distinti, i tagli sui 36 oggetti preesistenti modificati e sui 23 nuovi, 3.751 controlli dimensionali. Sul Gerber verificata la corrispondenza uno a uno delle due coppie di segmenti già sovrapposti di +1V1_LPDDR4.

## Geometria e margini residui

Da AA4, fra i due lanci, 76,2 µm su In3, F, In2 e In3. Aggiunte tre PTH 450/200 µm a (25,004 15,610), (23,793 1,357) e (47,850 2,380) mm. Ritorni a 1,335006, 1,190705 e 0,900222 mm. A nord riposizionate le piste A1_B e +1V1_LPDDR4. A est ridisegnati insieme EXP_GPIO2, DQ1_B e DQ2_B fra la via fissa di DQ15_B e d3fe68f2 di EMMC_3V3. Quest'ultima si sposta di 36 µm verso ovest, mantenendo contatti su B e In3, ritorno da 1,704373 a 1,670452 mm. Adattato il raccordo posteriore di EMMC_IO_1V8 presso R8003.

Piste DQ7_B 57,305154 mm, DQ1_B 62,732356, DQ2_B 54,001520. Escursione 8,730836 mm fra le tre, esclusi i barilotti, rispettivamente cinque, quattro e sei. A1_B 42,894405 mm, A0_B 52,736767. DQ15_B invariata con 20,345 µm residui sul limite di 31,5 mm. CKE0_A e clock eMMC invariati. NPU 51,181 µm sui 30,4 mm. Residui di crescita in µm per +1V1_LPDDR4 893,047, +1V8_SYS 747,659, GND 316,724, EMMC_3V3 780,926, EMMC_IO_1V8 501,880 ed EXP_GPIO2 585,554.

Minimi in µm oltre le regole da cam.json e guard.json. Pista verso rame 6,600, pista verso foro 7,599963, anello verso rame 7,599898, foro verso piazzola 63,620809, foro verso foro 400,222195, anello oltre 100 pari a 25. Foro verso piano 0,499396 oltre i 250 µm anche sul film. Riserve G9 e T9 a oltre 2,554 e 2,270 mm, H8103 e H8104 con 43,480 e 22,054 µm residui, bordo nord con 7,9 µm oltre i 250.

Da qualificare ritardi e skew del byte, diafonia nella tratta comune, integrità di segnale e alimentazioni, tolleranze CAM e di processo, in particolare la distanza dai piani.
