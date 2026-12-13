# WIFI_ANT fra J2001.1 e R2001.2

Da root con TMPDIR impostata e PHOENIX_REGISTRY sul registro eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-ant-io-sud.sh

Padre 70e39997bffe086d76ff5492f603af8057fab634, layout-auto-149-c57002d1.json, PCB c57002d1612dcbe18d3a95fa869db6b921c338a7617b9b7883bab64962406335. Copia f59cc2e6f24d8c7565785e6119015c03a9cf0fc5b3037d32946b9f0305b29dbb. Dopo ricarica una fusione fra 434 gruppi, reversibile al taglio della via centrale. 148 aperture su 135 reti, 1061 coppie pregresse e una nuova, 2042 controlli, quattro coppie USB su overlay, 121 firme DRC identiche per oggetto. Progetto, regole, librerie e piazzamento invariati.

RF da 200 µm per 22,960452 mm oltre a tre transizioni. Passaggio su In3 a sud della dorsale SYS di In4, poi su In2 fino a R2001. Presa IO a (57,300 16,800) sul tronco da 500 µm, ramo da 250 µm mantenuto, rame IO totale +6,017 mm. Modificati gomiti CPU, SYS, DDR, SPI, I2C e RESET_N. Due vie GND da 600/300 a 450/200 µm a y 16,190. Rimosso il ponte posteriore fra le masse a (58,5 15,7) e (59,4 17,2), collegate tramite i piani. Dettagli per UUID in margini.json.

Minimi residui Gerber ed Excellon in µm. Pista–rame 0,762898, pista–foro e foro–rame 4,29327, anello–rame 0,499712, foro–land 10, foro–foro 8,054657. Anello radiale minimo 125. Residui nominali molto piccoli da verificare in CAM.

In1 e In4 con un poligono ciascuno, 315 vie comuni conservate, perdita locale 1,898261 mm² per piano. Nove e sette intersezioni. Proiezioni oltre antipad propri sui tratti modificati in µm² fino a 876,613 SYS, 57,913 MOSI, 20,384 RF, 19,885 IO e 13,732 SCL. Fra gli altri tratti intersecati fino a 991 µm² su alimentazione DDR e 78 su PMU. Distanze RF dalla massa comune 0,660, 0,769 e 0,756 mm. Per RESET_N da 1,230 a 1,236 mm, DDR da 1,372 a 1,990 e da 0,834 a 1,449 mm, CPU da 2,731 a 3,345 mm. Da qualificare ritorni, impedenza e perdite RF, accoppiamento, caduta IO, SI e capacità produttiva.
