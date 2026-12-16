# LPDDR4_DQ5_A da U1.B5 a U2.E4

Da origin/hardware bea8ff6e8acb3b1c18c64f7545180b25a0c56805, layout-auto-104-267dc16f.json. SHA-256 manifest 8cd6aa0b0f889fb8b0ee65823df105295078f52925b8b0cb18ce35df63843003, PCB 267dc16f5afe9bec9dce1bbaec07fbf03d57933d7a7b8ff202fe22cd180eb1bd. Riprodurre dalla root con TMPDIR impostata e bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-dq5a-tronco.sh.

Candidato 493c3358eb1ba5af2708363f4763af491c5bdbd01c429c854b6b8c5aa47a4162. DQ5_A passa su B.Cu e In2 con PTH a (30,08 19,26). Ripresi i raccordi AB8 e AB10 sulla corona GND. La derivazione +3V3_IO da 200 µm ora parte dal termine della dorsale da 500 µm a (65,7 9,65) e passa a (65,51 7,64). Risparmio rispetto allo studio AB8 di 2,187346 mm. La lunghezza complessiva scende da 298,116334 a 297,555062 mm rispetto al padre. Restano 643,726 µm. Il ramo condivide 3,9 mm di dorsale. Caduta sotto carico da qualificare.

## Continuità e DRC

103 aperture su 94 reti, 1.106 coppie pregresse e una nuova, 3.353 controlli inclusa CS0 U1.B11–U2.H4. Le 88 firme residue coincidono col selettore USB, quattro controlli conservati. Nessuna firma aggiunta o spostata. KiCad dopo ricarica conferma entrambi i pad B5 ed E4 su ciascuna via DQ5_A sotto indicata. Identità, posizione, geometria e rete invariate. Uniche rimozioni via_dangling documentate in drc-delta.json e verifica.json.

- 343243ff-4254-4254-8f86-cc1a0e9aeaa1 collega F.Cu e B.Cu.
- e6a5dbed-c670-47e9-b59d-0f03435ccfeb collega F.Cu e In2.Cu.

## Margini residui

3.845 proiezioni identiche col selettore. TX1 senza variazioni di area o vertici, nessuna distanza di ritorno peggiorata. 3.394 sezioni. Margine NPU 51,181 µm sui 30,4 mm. DQ15_B a 31,402478 mm. DQ5_A totalizza 37,279468 mm di segmenti, misura che non rappresenta il ritardo. Stime elettriche, SI e qualifica di fabbricazione restano aperte.

Minimi in µm da cam.json e guard.json. Foro tracciato verso rame 0,362, foro nominale verso rame 0,499396, anello oltre 100 pari a 24,862, tra corone 0,499834, piste verso rame 1,391882, piste verso foro 2,222943, piazzole 7,539 e fori 131,70783. I residui inferiori al micron richiedono verifica CAM.

## Tagli fisici

2.939 tagli ereditati distinti, 46 oggetti preesistenti ritoccati e taglio simultaneo AB8–AB10 verificati. Su 33 nuovi oggetti DQ5_A, 24 tagli singoli ripristinano il padre. A (33,7 17,4) sette tratti da 12 a 40 µm sono più corti del diametro dei terminali tondi. Due raccordi da 169,706 e 160 µm restano dentro corone da 225 µm di raggio. Per questi nove casi KiCad conferma continuità al taglio singolo e ripristino esatto del padre al taglio dei tre gruppi in percorso.json. Le due vie recuperate e il PTH nuovo sono stati rimossi singolarmente con ripristino esatto. Dettagli in local.json.
