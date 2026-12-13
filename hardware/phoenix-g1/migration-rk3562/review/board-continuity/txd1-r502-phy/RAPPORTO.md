# PHY_TXD1 da U5.17 a R502.2

Padre layout-auto-183-c363176e.json nel registro 06acf7ba4fdfde96dc25bd0bd2d3150364681e55. Dalla root con TMPDIR impostata eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-txd1-r502-phy.sh. PCB c510a7972dff09c8082a37a75247c122c16a40692f334a31e4ae1d829cbfc734.

Una fusione, 182 aperture. Verificate 1027 coppie pregresse, nuova coppia e controlli locali per 1409 totali, quattro USB in overlay, 121 firme DRC identiche per oggetto. Progetto, regole e tabella invariati.

PHY_TXD1 percorre 47,725 mm di piste. A R502 la via occupa la precedente posizione RESET_N. RESET_N passa su In3 a est della via GND riposata e ridotta a 450/200 µm con anello nominale 125 µm. Il raccordo GND da 300 µm lascia 4,761 µm oltre i 250 µm richiesti dal foro RESET_N. Deviazione LPDDR4 a larghezze mantenute. SDA raggiunge il minimo di 76,2 µm. Minimi residui di isolamento sulle piste e sulle vie 0 µm, courtyard minimo misurato 10 µm. Dettagli per oggetto in margini.json.

Rispetto al padre si perdono localmente 2,903 mm² su In1 e 3,361 mm² su In4. Dieci distanze di ritorno peggiorano in returns.worse. Copertura per tratto in tracks e geometria dei piani in planes. Restano da qualificare tolleranze CAM, ritorni, temporizzazione RGMII e integrità delle alimentazioni.
