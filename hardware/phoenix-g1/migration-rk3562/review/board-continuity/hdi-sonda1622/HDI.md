# Phoenix HDI · U4.13

Il candidato di sviluppo unisce U4.13 al gruppo di R421.2 e C451.2 su VDD_LOGIC_COM. Nove aperture sul padre e otto sul candidato, una per rete. Le 1.201 coppie precedenti e la nuova unione sono verificate su entrambi i PCB ricaricati, insieme ai quattro controlli USB sul selettore. Rimane il solo avviso via_dangling su DM1_B. Distanza foro–pista su L4 confermata a 0,262184 mm sui due segmenti DQ12_A.

U4.12 resta collegato a L401.1. Passante SW1 riposata a diametri invariati, pista L3 da 0,30 mm. Riposati +3V3_SYS, EXP_GPIO0/1, EXP_SPI_CS0_N e VDDA0V9_IMAGE. Tutte le 910 piste da almeno 0,60 mm restano in sede. I due raccordi in rame F.Cu sui pad U4.12 e 13 raggiungono 0,20 mm da 0,15 mm al centro calotta. Distanza minima 0,20 mm senza riserva aggiuntiva.

Una nuova microvia GND collega il rame di U4.14 al piano L2. Il ramo dal centro calotta di U4.13 al nodo L3 misura circa 201,853 ps XY a 6 ps/mm, più un intervallo L1–2 e cinque L2–3. Nessun nuovo intervallo L3–4. Superficie persa rispetto al riempimento precedente di 8,251 mm² su L2 e 0,204 mm² su L5. Riferimento C2 invariato.

Prima della qualifica verificare corrente, stabilità del regolatore, ritorni, accoppiamenti e margini riportati nello [studio](studio.json). Il [controllo geometrico](process.json) distingue i bordi dei fori dal filtro conservativo dei dischi. Restano 123 intervalli centrali e lo stack nominale da 1,6 mm non è qualificato. Solo sviluppo.
