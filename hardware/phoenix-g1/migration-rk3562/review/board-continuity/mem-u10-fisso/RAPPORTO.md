# U2.U10 sul banco di L403.2

Padre 775391cc7fa338fc7d1bbc6c15341883feb3e9cf, layout-auto-221-0fab1d3d.json. SHA-256 candidato b13a7a96f4573e01eb6b94fefe90f079e1a04df6005813242af1115cd2243c24. Dalla root eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mem-u10-fisso.sh con TMPDIR impostata.

Il ramo da 0,20 mm misura 3,947 mm su F.Cu e In2. La PTH 0,45/0,20 in (32,510 / 12,334) mantiene gli anelli esterni e quello su In2. La rimozione dei soli anelli interni inutilizzati sulla via nuova conserva il riferimento di DQ12_B. Raccordo GND di T10 da 0,20 mm con via invariata a 0,662 mm dalla via nuova. Nessun ritorno comune pregresso si allontana. Perdita di 0,431921 mm² per piano, limite ovest x32,1595 oltre il confine T9 x31,955. Su In1 interessa solo alimentazione e massa, su In4 nessun oggetto. Nessuna pista modificata fuori riferimento oltre gli antipad propri.

Residui minimi in µm dai film e fori esportati, dettagli in margini.json

| Misura | Residuo |
|---|---:|
| Pista–rame | 25,912 |
| Pista–foro estraneo | 10,977 |
| Anello–rame | 11,726 |
| Foro–land T10 | 1,379 |
| Foro–via DQS1N_B | 1,590 |
| Foro–foro | 126,590 |

Una sola fusione, 220 aperture su 172 reti. Passano 1194 controlli incluse 989 coppie pregresse e il nuovo collegamento, quattro USB e confronto per oggetto delle 121 firme. Progetto, regole e tabella invariati. Margini nominali molto stretti. Da qualificare registrazione, anelli non funzionali in CAM, corrente, caduta e SI. F10 ancora aperto.
