# PHY_TXD2 da R503.2 a U5.16

Padre 050339e8338d89383da4ebf7870112e2f08ebac4, layout-auto-148-f59cc2e6.json, PCB f59cc2e6f24d8c7565785e6119015c03a9cf0fc5b3037d32946b9f0305b29dbb. Riproduzione dalla root con bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-txd2-pmu.sh usando TMPDIR. Il replay estrae le librerie dal registro e confronta i risultati salvati.

R514 traslata di (+65, +323) µm. Ripresi gli accessi MDIO, TXD1, RESET_N, le due vie +3V3_PHY e due masse. Conservata la sezione delle alimentazioni. +3V3_IO devia a est presso il banco LCD. +3V3_PMU raggiunge y 37,635 su In3 a sud di MDI2. PHY_TXD2 da 200 µm passa sul retro a ovest di H8105. Il tratto da (67,275 · 34,200) a (67,575 · 32,675) lascia 21,075 µm dal disco di raggio 2,710314 mm, tenendo conto del semispessore della pista.

Copia b7a16f390b64143f3309177e377ed757a0e3bda0c3d8113f1528bea2c4651430. Dopo ricarica 433 gruppi diventano 432, taglio reversibile. 147 aperture su 134 reti, 1062 coppie conservate più la nuova, 2043 controlli e quattro USB. Identiche 121 firme per oggetto anche sul combinato USB. Progetto, regole e librerie invariati.

Minimi residui nominali Gerber ed Excellon in µm. Pista–rame 0 sulle uscite a passo 400, pista–foro 77,764, land–rame 1,672, foro–land 3, foro–foro 8,338, anello–rame 0,4995, foro–rame 0,4994. Anello minimo 125. Courtyard R514–U5 105. Nessuna riserva di tolleranza aggiuntiva sulle uscite a limite.

In1 e In4 con un poligono ciascuno e 315 vie comuni mantenute. Perdita locale 4,6503 mm² per piano, 22 e 19 intersezioni. Proiezione massima fuori antipad locali sui tratti modificati 4050,19 µm² per TXD2 presso la transizione a (29,095 · 28,700). Sette nuove vie TXD2 distano da 0,655 a 2,039 mm dalla massa comune. Aumento per 00635b17 da 0,700 a 0,796 mm, 11f16c28 da 0,962 a 1,140 e d4db1853 da 1,259 a 1,691. Rame TXD2 62,788195 mm contro TXD1 47,273493 mm. Verificare ritardo e skew RGMII con le transizioni, ritorni, PI, SI e tolleranze CAM prima della produzione.
