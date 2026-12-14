# D25–E25, massa U1

Replay dalla root con TMPDIR impostata tramite bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-d25-tangente.sh. Padre 5970bb139b9553d803c332ba931f959e574764d8, layout-auto-139-81f809a7.json, sw1-arco. SHA256 candidato 21b444d10cd7a3a9c2a639ca0fc746a93a1f529228344b7c6df00a6d8fc0ac0a.

424 → 423 gruppi, taglio del ponte ripristina la partizione precedente. 139 → 138 aperture su 127 reti. 1072 coppie, 1114 controlli ulteriori e quattro USB. 121 firme invariate per oggetto e coordinate. Progetto, regole, librerie, piazzamento e vie DDR invariati. Variazioni geometriche per UUID in margini.json, prove di erosione e riserve in vincoli.json.

Via EMMC_D0 a (47,966 16,331) mm. Tre piste da 200 µm su In3 raccordate lungo le tangenti fra questa via e VCCA_1V8, spostati CS0, CLK e SCL. Adeguati CPU e GPU su In2, ADC e massa sul fronte. Ponte GND largo 200 µm, erosione 95 µm per lato verificata fra D25, E25, E26, F25, F26 e via comune. Gerber ed Excellon danno residui minimi in µm di 0,041708 fra piste, 0,052612 anello–rame, 0,09583 pista–foro, 0,832954 foro–land, 161,323973 fra fori e 25 sulla corona oltre 100.

321 vie comuni di massa, distanza di EMMC_D0 0,893 → 0,977 mm. Sui due piani solo EMMC_D0 intercetta perdite di riempimento, dettaglio per oggetto in planes. Sul bordo delle nuove piste restano piccole porzioni senza riferimento, su DQ13_B fino a 15,822 µm² per segmento e su EMMC_IO_1V8 area unita 267,40 µm² contro 31,24. Verificata copertura sottraendo 6 µm per bordo a tali segmenti. DQ13_B ancora aperta, lunghezza totale 3,116 → 5,109 mm. Prima di produzione verificare compensazione DDR, ritorni e accoppiamento, corrente e tolleranze CAM per i residui submicrometrici. Nessuna qualifica SI o produttiva.
