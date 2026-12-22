# Phoenix HDI · retroazione DDR_FB

U4.27 raggiunge il gruppo R432.1 e R431.2. Restano cinque aperture su cinque reti rispetto alle sei del padre. Verificate 1.205 coppie, incluse le 1.204 pregresse, e quattro controlli USB sul selettore. Rimane la stessa firma via_dangling. Il controllo DM1_B su L4 misura 0,262184 mm verso entrambi i segmenti DQ12_A.

La stima fino al centro di R432.1 è 156,711 ps XY più due transizioni L1–2. La distanza dalla sola passante GND più vicina per VCCIO_ACODEC passa da 2,828 a 3,010 mm. Il nuovo ramo impiega due microvie L1–2. Un ritorno L2–3 affianca la riposa locale. Restano 126 intervalli L3–4. Invariata la proiezione C2. I due innesti su L3 presso il ramo GPU sono stati riposati a T. Riesaminare il rumore su DDR_FB, i riferimenti di piano, la prossimità alle alimentazioni e la sezione locale di +3V3_SYS fino a 0,127 mm su L1, 0,45 mm su L3 e di +3V3_IO a 0,80 mm nella curva orientale.

Lo [studio](studio.json) riporta i tempi geometrici, i ritorni e le perdite di copertura. Il [controllo geometrico](process.json) misura i bordi dei fori separatamente dal filtro conservativo tra dischi. Verificare i margini inferiori al micrometro e le tolleranze di fabbricazione. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.
