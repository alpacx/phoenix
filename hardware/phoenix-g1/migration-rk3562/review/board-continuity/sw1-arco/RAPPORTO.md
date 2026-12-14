# SW1 fra U4.12 e L401.1
Da 03b16dee18ff, layout-auto-140-b14ae1c1.json. SHA256 81f809a72f73f89b660821c022ea7303129141a8f7ea8c864af57f39f8eccf30. Dalla root con TMPDIR impostata eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sw1-arco.sh.

Unione unica, 425 → 424 partizioni. Rimuovere una qualunque delle due vie SW1 ripristina le partizioni iniziali. 140 → 139 aperture, 127 reti, 1071 coppie e 1114 controlli ulteriori, quattro USB in overlay. 121 firme invariate per UUID e posizione. Regole, progetto e tabella librerie identici.

C485 traslato 400 µm a est, courtyard residuo 80 µm. SW1 percorre 11,506 mm con lancio da 200 µm e tronco In2 da 300 µm. Erosione simulata per lato superata a 40 µm sul lancio U4.12 (ovale largo 150 µm), 145 µm su In2 e arrivo. Il primo lancio identico nella prova precedente non reggeva 45 µm. IO allungata 7,759 mm, tronco da 500 µm verificato a 245 µm. LPDDR4 di alimentazione allungata 1,505 mm, collo da 600 µm verificato a 290 µm. 

Gerber ed Excellon in margini.json e vincoli.json. Residui minimi in µm oltre le regole: rame piste 0 (CS0 contro CLK a 200 esatti), pista-foro 6,084, pad-rame 70, pad-foro 630,89, anello-rame 0,4996, foro-rame 75,50, foro via-piazzola 107,55, fra fori 1023,98, corona 25 oltre 100. Margini submicrometrici sui GPIO. 

321 vie comuni di massa, nessuna distanza pregressa peggiorata. Nuove vie a 3,613 e 2,326 mm dalla via GND comune più vicina. SW1 coperta da In1 salvo antipad propri. Restano discontinuità preesistenti di In4. Sulle porzioni riprogettate la superficie proiettata senza massa varia di +1,20 µm² su CLK, +0,45 su CS0 e −13,09 su LPDDR4. Verificare in CAM contatti e tolleranze, corrente, caduta, riscaldamento, accoppiamento SPI e area del circuito di commutazione prima di produzione. Nessuna qualifica elettrica o SI.
