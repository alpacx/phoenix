# Phoenix HDI · VCCIO_SD

U4.29 raggiunge C464.1. Resta PMIC_SW3. Il [controllo sul rame ricaricato](studio.json) verifica le 1.208 coppie precedenti e la nuova, oltre alle quattro USB. Un solo avviso via_dangling pregresso. Nessuna variazione locale su U8001.C2. DM1_B su L4 conserva 0,262184 mm. Le 441 vie GND sono connesse e le distanze comuni alla via GND L2–3 più vicina non aumentano.

## Ramo SD e riferimento

Dal centro del pad alla transizione di C464.1 il percorso misura circa 108,121 mm, pari a 648,726 ps XY più 4 t12 e 10 t23. La nuova uscita ACODEC verso C463 usa cinque intervalli laser coassiali al posto del precedente percorso con passante connessa. Gli intervalli L3–4 passano da 127 a 128. Verificare corrente, caduta, impedenza del disaccoppiamento, accoppiamento con DDR_FB, LPDDR4, USB e commutazioni del PMIC. Riesaminare i raccordi poligonali da circa 0,120 mm su U4.26–29 e U4.31 e la continuità dei piani. Le proiezioni perse sono 31,057 mm² su L2 e 0,281 mm² su L5. La distanza massima da GND L2–3 sulle vie di segnale modificate è circa 4,000 mm.

## Margini da riesaminare

Controllare U25, J2, il bordo a 0,430 mm e la riserva H8105 a 0,0567 mm. Sul rame modificato il minimo continuo è 0,200 mm, senza riserva geometrica su U4.34. Il minimo da bordo foro a rame estraneo è 0,2501 mm. Il filtro conservativo tra dischi passa da 331 a 335. Le [distanze fra bordi dei fori](process.json) sono misurate separatamente. Stack nominale da 1,6 mm senza qualifica. Restano aperti i controlli CAM, meccanici, termici e SI/PI. Solo sviluppo.
