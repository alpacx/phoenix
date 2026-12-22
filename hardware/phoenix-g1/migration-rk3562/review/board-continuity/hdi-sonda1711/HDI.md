# Phoenix HDI · retroazione GPU

Il collegamento VDD_GPU_COM tra U4.8 e il gruppo R422.2–C452.2 porta le aperture da sette a sei. Su entrambi i PCB ricaricati sono verificate le 1.203 coppie precedenti e la nuova, con quattro controlli USB sul selettore. Rimane lo stesso avviso via_dangling. Il margine di DM1_B su L4 resta invariato, con 0,262184 mm dal bordo del foro a entrambe le piste DQ12_A.

La riposa comprende due raccordi F.Cu, il ramo SW2, VDD_NPU e le alimentazioni presso U4. RESET_N attraversa il tratto su L5. Sei nuovi intervalli laser, due per ciascuna coppia L1–2, L2–3 e L5–6. Restano 126 intervalli L3–4. Le due nuove vie GND L2–3 compensano localmente la riposa di due passanti. C2 invariato. La distanza alla sola passante GND aumenta per cinque vie locali. Controllare i due innesti su L3 a 31,225° e 41,458° e la retroazione GPU, stimata a 56,235 ps XY più due transizioni L1–2. Copertura persa di 3,582 mm² su L2 e 1,640 mm² su L5.

Prima della qualifica verificare i ritorni del banco B, il percorso di retroazione vicino alla commutazione e le riserve geometriche inferiori al micrometro. Lo [studio](studio.json) riporta tempi, proiezioni e perdite di copertura. Il [controllo geometrico](process.json) misura i bordi dei fori separatamente dal filtro conservativo tra dischi. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.
