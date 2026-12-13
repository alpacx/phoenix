# RESET_N da U4.67 a R412.2

Padre fd7a0ffb2d8e2eacf0840f6b5992b1048b59285f del registro, manifest layout-auto-151-b2a11598.json di SHA-256 4f0610a8afec2bca4f3f2523ff8ea091870ec0b85ff702fb1c43267aa0b75fd9. PCB padre b2a11598c00b9c7e05ac2795d2aacd9f275dca433de893a4b7f21c9fe5c735ee.

Da root con TMPDIR impostata e PHOENIX_REGISTRY sul registro eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-reset-u4-est.sh

Il percorso da 200 µm passa sul retro fra C480, TP10 e C485, su In3 a sud di U25 e di nuovo sul retro fino alla via del tronco orientale. Tre nuove transizioni 450/200 µm. Il ramo PMU da 250 µm passa fra le vie RESET_N e WIFI_REG_ON. Gomito di I2C0_SCL arretrato di 40 µm, larghezza invariata. Le due vie di massa presso U25 restano collegate e fuori dalle piazzole. U1.1P12 resta isolato.

## Limiti

La punta su U4.67 entra di soli 6 µm nel pad, con bordo a 5,220 mm e punta a 5,226 mm. Il raccordo +3V3_SYS verso U4.66 scende a 127 µm. La continuità nominale richiede verifica CAM della presa e verifica elettrica della corrente sul collo. Il percorso più lungo richiede verifica di temporizzazione e rumore. Nessuna qualifica di produzione.

## Controlli e margini residui

PCB 163651df8a3e7eb78a0bee3e34e0523e62751ed36b584f22b50ad5a2dadd9cf7. 436 → 435 gruppi, 150 aperture su 137 reti. 1059 coppie conservate e una nuova, 2039 controlli nativi, quattro USB. Il taglio della via presso U4 ripristina la partizione precedente. Stesse 121 firme per oggetto. Invariati progetto, regole e tabella delle librerie.

Gerber ed Excellon dopo ricarica in margini.json. Residui minimi in µm oltre le prescrizioni nominali di 0,459 fra piste presso U4, 10 sul pad C485.1, 78,483 pista–foro, 20 foro–land sulla stessa rete, 32,409 fra fori, 0,499 per anello–piano e 75,499 foro–rame estraneo. Anello radiale minimo 125. RESET_N cresce di 23,007 mm e +3V3_PMU di 0,862 mm.

315 vie comuni ai due piani. Le tre nuove vie sono a 1,520, 1,230 e 0,758 mm dalla massa comune più vicina. Cinque distanze pregresse aumentano. Entrambi i piani restano connessi, con perdita locale di 1,876 mm² per piano. Su In1 la perdita interessa RESET_N e +1V1_LPDDR4, su In4 anche SCL, WIFI_REG_ON e una land senza rete. Le proiezioni oltre gli antipad propri includono RESET_N presso C485, RECOVERY_ADC e +3V3_SYS. Le aree per oggetto in margini.json distinguono scoperture totali e perdite nuove. Qualificare i ritorni elettricamente.
