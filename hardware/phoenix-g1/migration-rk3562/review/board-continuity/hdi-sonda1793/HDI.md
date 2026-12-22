# Phoenix HDI · VDD_NPU_COM

U4.64 si unisce al gruppo di R424.2 e C454.2. Restano tre aperture su tre reti dalle quattro del padre. Verificate 1.207 coppie incluse le 1.206 del padre e quattro controlli USB. Rimane la stessa firma via_dangling. U8001.C2 invariato e DM1_B su L4 a 0,262184 mm.

La tratta lunga richiede verifica elettrica. Dal centro di U4.64 a R424.2 si stimano 513,467 ps XY più t12, t23, t34, 5 t45 e t56. Il nuovo passaggio centrale porta il totale L3–4 a 127. Distanza massima di 4,310 mm alla via GND L2–3 più vicina per le nuove transizioni. PMIC_VDC si avvicina al ritorno L2–3 mentre si allontana dalla sola passante da 1,667 a 1,745 mm. Raccordi di rame presso U4.64 e U4.67 da circa 0,120 mm, U4.65 circa 0,150 mm.

Lo [studio](studio.json) misura 3,599 mm² persi su L2 e 50,525 mm² su L5. Rivedere la copertura di +5V_MAIN, Wi-Fi, SPI e le transizioni presso U4 e R424.2. Il [controllo dei fori](process.json) è separato dal filtro conservativo tra dischi. Verificare le tolleranze e le riserve inferiori al micrometro. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.
