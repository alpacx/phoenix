# MDC da U1.AC1 a U5.13

Padre layout-auto-184-77b56de7.json, registro 3fa57a5b0143143cdfaa6eadadbf2b26b0979b2b. Riprodurre dalla root con TMPDIR impostata e bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdc-ac1-phy.sh. PCB c363176e4582b93a21476be79beed268ed4756adc3be6fec7438a9c8adb017a0.

Una fusione, 183 aperture. Verifica delle 1026 coppie precedenti, nuova coppia e controlli locali, 1408 in totale. Quattro controlli USB in overlay. 121 firme DRC identiche per oggetto. Regole, progetto e tabella invariati.

MDC percorre 44,012 mm di piste da 0,20 mm su F e In2 con quattro PTH. Il passaggio sotto U1 richiede deviazioni di RESET_N, PMIC_INT_N, alimentazioni e SDA. MOSI e SDA scendono a 100 µm nei tratti indicati in margini.json, minimo di regola EXP 76,2 µm. C2005 e R2011 spostati a est per togliere i fori dalle piazzole. Courtyard minimo 20 µm fra R502 e R1503. Gerber ed Excellon danno isolamento a limite nominale presso U5 e +1V0_PHY, 1,206 µm residui sul foro PHY_RESET_N e 1,480 µm sugli anelli SDIO più vicini.

La PTH +3V3_IO di Y2001 resta a 56 µm dal rame della piazzola omonima. Mancano 44 µm all'obiettivo prudenziale di 100. Nella luce di 1 mm tra le piazzole, foro da 200 µm e anello esterno da 450 richiederebbero 1,025 mm con MDC e i due isolamenti. Valutare maschera e tolleranze CAM. Il controllo registra il deficit e verifica separatamente questo caso. Nessuna deroga alle regole KiCad.

In1 e In4 restano ciascuno un poligono con perdite locali di 2,636 e 2,579 mm². Da 302 a 301 vie GND comuni. Il buck WiFi conserva il ramo da 0,30 mm verso (58.652,24.423), perde la seconda cucitura sud. Dieci vie hanno la cucitura più vicina più lontana, massimo 2,8625 mm nel gruppo. Per MDC massimo 2,6282 mm. Verificare su banco il ritorno del buck, la prossimità al nodo di commutazione, il prelievo VDD_CPU spostato e il rumore sul sense. Sotto MOSI restano 0,007425 mm² fuori riferimento locale. Restano aperte qualifiche SI, temporizzazioni SDIO, corrente, termica e produzione.
