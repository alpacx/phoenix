# L402.2 verso U1.1F12

Eseguire bash replay-gpu-load.sh dalla radice con PHOENIX_REGISTRY sul registro. Padre 817ef1d9f1ce, layout-auto-209-1e7c43f8.json. SHA-256 della copia c22a9882ac84bce48048c5bb581c2329408632ed80cc0c5759154dc7d171d549.

Unica fusione, 208 aperture su 170 reti. 1001 coppie pregresse più una, 1206 controlli complessivi e altri quattro USB. 121 firme invariate anche con il selettore. Il banco C432 resta separato.

Via GPU 0,45/0,20 a (51,244 / 14,95), rami 0,40 mm con strettoia In2 da 0,28 mm per circa 1,14 mm. +3V3_IO spostata presso EMMC_D0. Ritorno GND originale conservato a 1,196 mm, nessuna distanza pregressa peggiora. Via +1V1_LPDDR4 a (54,999 / 14,745), ritorno a 0,8023 mm. Il passaggio di SCL a sud della via GND e a est della nuova via del banco GPU richiede la deviazione MOSI. Le perdite di piano sotto rame riguardano solo i lanci delle due alimentazioni.

Somma delle ombre fuori piano per segmento in mm² prima e dopo, inclusi vuoti pregressi e sovrapposizioni ai vertici. CLK 0,921668 → 0,921667, CS0 0,919644 → 0,919558, SCL 1,000104 → 0,916431, SDA 0,685600 → 0,676292. +3V3_IO 8,957992 → 8,957999 con 7,51 µm² aggiuntivi. Restano attraversamenti della dorsale +3V3_SYS da qualificare.

Margini residui in margini.json. Foro verso land almeno 163,93 µm, pista verso foro estraneo 3,94 µm, anelli GPU 11 µm e LPDDR4 2,26 µm. CS0 conserva 0 µm residui sul tratto collineare preesistente presso (58,35 / 7,85), distanza 200 µm. Minimo positivo sulle piste 2,26 µm. Da qualificare CAM, portata della strettoia, feedback GPU e integrità dei segnali.
