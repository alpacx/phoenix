# DEBUG_TX da U1.AE20 a TP12

Padre 816aba075dcf8b5c447b614332f22ab2ff532451, layout-auto-170-9c675e10.json (SHA-256 4dcfc1ddcb5bb15129740f1d97beeea05c3f3f222ec38da0a7d84f268b9242a6), PCB 9c675e10d204ff384cf07e03ecb14d243c6454ddb8d8a30990b6ba9f702352d2. Riproduzione dalla root con TMPDIR impostata e registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-debug-ae20.sh

TP12 rimane sul retro, centro (45,585 26,49) mm. Aggiornare le coordinate della dima e verificare accessibilità fisica. Courtyard residuo verso C1606 di 18,727 µm. Il lancio verso ovest con C1606 a nord interferiva con VDD_LOGIC. Foro invece a (46,25 25,078), C1606 traslato di 170 µm a ovest, VDD_LOGIC a 0,30 mm fra i pad. Il raccordo GND da C1606 a C1682 scende da 0,85 a 0,53 mm. C1641 ora raggiunge direttamente la cucitura GND a (47,116 24,837). Verificare impedenza del ritorno e disaccoppiamento CPU sul prototipo.

MOSI passa a foro 0,20 e land 0,45 mm. CS0 lo aggira a sud. Su In3 CLK e SCL si spostano insieme, su In2 cambia WIFI_HOST_WAKE. Restano da qualificare CAM, tempi SPI, SI e alimentazioni.

PCB e247db7e46d786d1e75e1f2dc73cb9115fabe4abe831e72dc67899b1f9a3fdef. Dopo refill e reload 169 aperture su 150 reti. Unica fusione verificata anche per interruzione separata di lancio, foro e pista posteriore. 1041 coppie, 678 controlli locali, quattro USB con overlay e 121 firme via_dangling identiche per oggetto. Regole, progetto e tabella librerie invariati.

DEBUG_TX misura 2,112 mm di piste. Residui minimi nominali sulle piste e sui pad modificati 9 µm rame, 5,645 µm foro. Sulle vie 125 µm di anello, residuo rame 12,20 µm, foro verso piani 0,499 µm. Il restringimento geometrico conserva un percorso a 250 µm di erosione fra le masse dei tre condensatori, 149 µm su VDD_LOGIC e 99 µm su DEBUG_TX, CLK, SCL e WAKE. Valori CAD senza tolleranze di fabbrica.

303 cuciture comuni. Distanza minima 0,899 mm dal foro DEBUG_TX e 2,239 mm da MOSI, nessun peggioramento sulle vie preesistenti. Su ciascun piano circa 0,406 mm² persi e 0,366 mm² recuperati. Zero area scoperta oltre gli antipad locali sugli oggetti modificati e sulle proiezioni interessate dalla perdita. Dettaglio in margini.json.
