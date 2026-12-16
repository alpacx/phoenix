# U1.A16 sulla massa comune di U4.69

Dalla root eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-a16-doppio-ritorno.sh`. Commit eafefcf191cce04b23ac4ef70f4b553fa2100f93, layout-auto-101-0d9dc2ea.json. SHA-256 manifest e5a7668f547e841a0013ad0f5487d6191ef83bc13222cbebbf9b861d0d7ffb12. PCB padre 0d9dc2ea5bb0a789b00e7a31b317756f3cdfa2c17d1989f2e732da1afbef5e88.

Candidato 645a0f3f1931322e9ec2cb5f8206b2db23545049910c033b1a01d0c6c61de106. Da 101 a 100 aperture su 92 reti. Ricaricati 2.008 pad in KiCad 10.0.7. Una sola unione, da 386 a 385 gruppi. Confermate le 1.109 coppie precedenti e la nuova, 3.359 controlli. Componenti, regole, librerie, clock eMMC, finestra M6 e alimentazioni conservati.

## DRC, ritorni e USB

Invariate le 84 firme, confrontate con molteplicità, tipo, gravità, UUID e posizione. Nessuna via_dangling aggiunta, rimossa o spostata. Le quattro vie ricollocate di A0_B e A1_B erano già risolte nel padre. Ogni via di segnale raggiunge i due pad terminali e ha contatto diretto su entrambi gli strati di segnale. In electrical.json i due percorsi ordinati e le prove KiCad.

- 54a13c8e-3e6f-520e-88a5-1472a9d08889 a (43,750 13,050) mm, nello spazio liberato da c39c2f4f, collega F.Cu, In1.Cu e In4.Cu.
- 16a61bc1-79d2-5bbd-b909-c7fb69fb8078 a (46,525 12,896) mm collega In1.Cu e In4.Cu accanto alla nuova uscita A0_B.

Entrambe le PTH 450/200 µm raggiungono 595 pad. 348 ritorni comuni, due in più. Nessun aumento delle distanze pregresse. Un contorno per piano, guadagno di circa 0,99334 mm² per piano. Nessun aumento di area scoperta oltre gli antipad locali. Copertura integrale sotto i 504,948 µm di pista GND da 200 µm. Espansione verificata di 77.724 nm prima della perdita di copertura, partenza a 53,151 µm dal centro del pad.

Il selettore conserva le 84 firme del candidato, tutte le coppie del layout e le quattro USB. Il delta degli oggetti è identico alla sovrapposizione sul padre. Confermate le 3.963 proiezioni e i vertici TX1_N. Nessuna differenza sugli oggetti estranei.

## Tagli e margini residui

3.100 tagli distinti ereditati, 56 oggetti preesistenti ritoccati. Le prove singole e di gruppo sono in local.json e percorso.json. Asportare la via principale oppure la parte terminale della pista ripristina le isole iniziali. Le prime due sezioni hanno sovrapposizione di rame. La via aggiuntiva resta indipendente. Ogni nuovo tratto dei segnali interrompe la stessa coppia della rispettiva via originale. 3.548 prove di sezione.

Minimi in µm da cam.json e guard.json. Pista verso rame 7,7, pista verso foro 9,644893, anello verso rame 58,444893, foro verso piazzola 39,781507, foro verso foro 152,079729 e anello oltre 100 pari a 25. Foro verso piano 0,499396 oltre i 250 µm anche nel tracciato, da rivedere in CAM. Margine bordo nord 581,9 µm sugli interventi, riserve G9 e T9 a oltre 6,984 e 10,570 mm. Residui di crescita GND 306,139 µm e +1V1_LPDDR4 433,785 µm. Restano 51,181 µm sui 30,4 mm NPU e 97,522 µm sui 31,5 mm DQ15_B. CKE0_A invariata.

A0_B passa da 50,868665 a 52,792263 mm di piste, A1_B da 42,639023 a 42,953810 mm. Restano sette e quattro PTH, distanze massime dai ritorni 1,792137 e 1,316368 mm. Scarto geometrico di 9,838453 mm esclusi i barilotti. Da qualificare ritardi, skew, integrità del segnale e processo di fabbricazione.
