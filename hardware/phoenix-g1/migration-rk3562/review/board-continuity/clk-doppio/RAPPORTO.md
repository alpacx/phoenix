# Clock eMMC fra U8001.M6 e R8004.2

124 collegamenti aperti su 114 reti, uno in meno. Rimane aperto EMMC_CMD verso U1.M26. PCB 10d184c1af4a975fab12fb5acca8d0ca4c1960f9f7715e98d89d19e1305f26c3. Il registro 070fff13fe88bb437881b39c9e564669585d1daf adotta cmd-portico tramite layout-auto-125-f1446d06.json, SHA-256 17d931a9445b275f316a71c1bbc83ad52dcfd1853a903145a802cb86c08d7801. Il padre f1446d063630c8090c854e1a064dc55d9f3dca21a184f21d808c8915a5e11b73 rimane invariato.

Riproduzione dalla radice con TMPDIR impostata

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-clk-doppio.sh

## Geometria e vincoli

26,356226 mm di piste da 200 µm fra F e B, quattro vie da 450/200 µm e due nuovi ritorni di massa. Lunghezza planare senza barili. Il conteggio delle partizioni passa da 410 a 409. Ciascuna delle quattro interruzioni del clock ripristina la partizione del padre. Verifica di 1.086 coppie, 2.662 controlli e quattro coppie del selettore. Le 121 firme via_dangling conservano UUID, coordinate e gravità. Progetto, regole, librerie e impostazioni DRC invariati. Vedere verifica.json, drc-delta.json e selector.json.

Due rami F di VDD_GPU fra 50,934 · 15,017 e 51,543941 · 14,489934 mm mantengono il percorso da 400 µm e affiancano quello da 220 µm. Il modello rettangolare dà 3,194 e 3,682 quadrati, in parallelo 1,710 contro 2,114 precedenti. Il modello trascura la sovrapposizione con 8c57d2b6, gli effetti di diffusione e la ripartizione effettiva di corrente. VDD_GPU aumenta di 1,719 mm di rame totale. PMIC_SW2 aumenta di 9,573 µm. Verificare elettricamente queste variazioni e il riposizionamento di C1635 e C1645.

Il vertice In3 di VCCA1V8_IMAGE a 50,408 · 13,195 conserva la sovrapposizione sul taglio 23b76fa9. Il raccordo B ff8d089a verso 51,530 · 16,320 mantiene C1635.2 collegato interrompendo d6ecdc20. Entrambi i guasti isolavano gruppi sulla variante precedente. Restano fermi il foro DDR f89b2666, la transizione 95ec45a0 e C1614.

## Margini geometrici residui

Le 855 sezioni di sections.json includono 683 serie del padre. Verificati riserve, passaggi futuri e allargamenti. Residui minimi oltre le distanze richieste, in µm, su rame e forature esportati

| Controllo | Residuo |
| --- | ---: |
| Pista verso altro rame | 0,061878 |
| Corona verso altro rame | 0,530574 |
| Foro verso rame | 0,098188 |
| Foro verso piazzola | 0,213776 |
| Foro verso foro | 1,243141 |
| Cortili | 20 |
| Corona radiale oltre 100 | 25 |

La lunghezza cumulata a larghezza fino a 150 µm scende da 10,617645 a 10,581343 mm su EXP_SPI_CLK, da 11,375589 a 11,343819 su EXP_SPI_CS0_N e da 10,373670 a 10,283383 su EXP_I2C_SCL. Residui di incremento rispettivamente 30,637, 34,327 e 278,862 µm. Per +3V58_WIFI restano 29,251 µm. Dati in budget.json.

I ritorni comuni a In1/In4 passano da 334 a 336. Distanza massima di una via CLK dal ritorno comune più vicino 1,420176 mm arrotondata per eccesso. Peggiorano tre distanze in mm, mantenendo lo stesso ritorno più vicino. LPDDR4_DQ10_B da 0,597 a 0,924, EMMC_IO_1V8 da 1,120 a 1,453 e RECOVERY_ADC da 0,936 a 0,967. Le quote sono distanze geometriche. Le aperture pregresse rimangono in windows.json. Il dato M6_window in margini.json ripete il controllo della riserva del padre, ora occupata dal clock.

I residui submicrometrici richiedono qualifica CAM. Restano da verificare corrente, termica, SI, temporizzazioni, impedenza e ritorni fisici. Nessuna prova su prototipo. Scheda incompleta.

## Interruzioni su copie ricaricate

In local.json sono distinti 176 confronti di partizione, 16 prove sui terminali, tre confronti del ramo PHY e sei casi in cui il padre perde una connessione e il candidato mantiene l’intera partizione. Questi ultimi riguardano il Wi-Fi, il tratto SPI 218, VDD_CPU, due tratti CS0 e il ramo 8c57d2b6 GPU. Per SPI e VCCQ i tratti con la stessa funzione sono scambiati fra le azioni 226 e 230 e fra 192 e 246. I confronti coprono entrambe le corrispondenze e i due tagli combinati. Rimuovere singolarmente i rami GPU 166 e 255 conserva tutte le connessioni, rimuoverli insieme equivale a tagliare 4e912025 nel padre. Le prove sono rimozioni di oggetti CAD, senza modello del guasto fisico.

In inherited.json sono superati 481 confronti con il padre, inclusi i 478 tagli precedenti e le interruzioni su M5, barile CMD e pull-up. Ogni prova ripristina le isole dei pad e gli identificatori di rame dopo la rimozione temporanea.
