# LPDDR4_DQ9_B fra U1.C27 e U2.Y11

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq9b-doppio-fianco.sh`. Commit 3f6ddb9d419457a733bafce67cd2e6c415a89955, layout-auto-97-c0a938d1.json. SHA-256 manifest f4f7ba5ef9e5795056d713f33877b743b1c33a885f6588500aa2c418a36d5b2b. PCB padre c0a938d126e385828e3369c3f4cd78c87100419904a11204bbc8414b7f4be813.

PCB 39acc6a884839249ad436cf10ca3b9e55d5197ac0adece85d14e58d6443251f8. KiCad ha ricaricato 2.008 pad, 13.002 piste e vie. Conservate 1.113 coppie incluse CS0, DQ5_A e DQ7_B. Una coppia nuova e una sola fusione, da 382 a 381 gruppi. 96 aperture su 88 reti.

## DRC e continuità

76 firme uguali su PCB e selettore per severità, tipo, UUID, posizione e molteplicità. Le uniche due rimozioni via_dangling riguardano LPDDR4_DQ9_B. Rete, posizione e geometria intatte. In verifica.json e drc-delta.json i contatti diretti prima e dopo e i due pad U1.C27 e U2.Y11 connessi da KiCad su ciascuna via.

- 418602c2-fff1-458b-bc77-cf2f5d1f2c6f a (49,500 14,650) mm, da F a F e B. Ritorno a 1,103986 mm.
- 64cd09b4-7c46-4bea-9fc9-bd410da52bff a (33,200 14,200) mm, da F a F e In3. Ritorno a 0,625001 mm.

Ripetuti 3.284 tagli distinti, controllati i 51 oggetti preesistenti modificati e gli undici tagli singoli e d'insieme sui segmenti suddivisi di A1_B, DQ7_B e DQ5_A. Corrette anche le sovrapposizioni di +1V8_SYS e GND che alteravano i tagli di 225ff1ab e a0714b4b. Togliendo uno qualunque dei 42 nuovi oggetti DQ9_B, o una delle due vie risolte, si ritrova la partizione del padre. Verificate 3.873 sezioni.

Quattro coppie USB, delta fisico del selettore identico a quello sul padre, contorno TX1_N e 4.115 proiezioni confermate in entrambe le configurazioni. In1 e In4 con un solo contorno e 348 PTH di ritorno comuni. Su ciascuno circa 1,168800 mm² tolti e 0,544746 mm² recuperati. Nessun peggioramento delle distanze pregresse o di area scoperta oltre gli antipad locali.

## Percorso e margini residui

Da Y11 la linea percorre In3, F e B a 76,2 µm fra i lanci. Nuove PTH 450/200 µm a (24,098 15,626) e (50,484 5,840) mm, ritorni a 0,693311 e 1,040769 mm. Rimangono fermi RECOVERY_ADC e il clock eMMC. Riposizionati senza cambio di faccia o rotazione R201 di 152,5 µm verso sud, C2301 di 100 µm verso est e 28 verso nord, C445 di 50 µm verso est. ZQ scende da 1,600031 a 1,447535 mm. Confermati i contatti effettivi delle vie ritoccate, inclusi i 48,390 µm di sovrapposizione sui sei strati fra b050fd70 e cef52a8f di +1V8_SYS.

DQ9_B misura 72,176284 mm di piste, con quattro barilotti. Rispetto a DQ15_B, 31,479655 mm con quattro barilotti, lo scarto di pista è 40,696629 mm. Differenza da qualificare prima dell'uso del byte. DQ1_B 62,710610 mm, DQ2_B 53,973336, DQ7_B 57,150141, A0_B 52,658456, A1_B 42,902456 e DQ5_A 37,282386. DQ15_B conserva 20,345 µm sui 31,5 mm, NPU 51,181 µm sui 30,4 mm. CKE0_A invariata. VDD_GPU cresce di 23,979 µm a sezione invariata. Residui di crescita in µm per +1V1_LPDDR4 594,183, +1V8_SYS 740,742, GND 395,932, EMMC_IO_1V8 559,885, +3V3_SYS 33,283, PMIC_SW2 28,229, EMMC_3V3 780,926 ed EXP_GPIO2 585,554.

Minimi in µm oltre le regole da cam.json e guard.json. Pista verso rame 2,65, pista verso foro 3,792397, anello verso rame 0,499849, foro verso piazzola 3,07628, foro verso foro 1,978642 e 2,471719 sul tracciato, anello oltre 100 pari a 24,579166 dopo arrotondamento. Foro verso piano 0,499396 e 0,080260 sul tracciato. Il minimo Excellon è sul foro preesistente 3fd490d2 senza spostamento, a (54,925 7,280) mm nel file di foratura. Rimosso soltanto l'anello B inattivo. Riserve G9 e T9 a oltre 3,718 e 1,405 mm. H8103 e H8104 con 4,691 e 4,597 µm residui, foro a (53 4) con 181 µm, bordo nord con 2,45 µm oltre i 250. Separazione minima dei cortili 12,5 µm fra R201 e U2.

Restano da qualificare lunghezze e ritardi di byte e strobe, diafonia, alimentazioni, montaggio dei passivi e tolleranze CAM. Attenzione ai margini submicrometrici sui piani.
