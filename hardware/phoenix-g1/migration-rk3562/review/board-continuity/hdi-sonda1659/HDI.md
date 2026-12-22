# Phoenix HDI · U4.5

Unica unione di sviluppo tra U4.5 e il gruppo di C1631.1 su VCCA1V8_PMU. Otto aperture sul padre e sette sul candidato, una per rete. Verificate le 1.202 coppie precedenti e quella nuova su entrambi i PCB ricaricati, insieme ai quattro controlli USB sul selettore. Rimane il solo avviso via_dangling. Distanza foro–pista DM1_B su L4 confermata a 0,262184 mm sui due segmenti DQ12_A.

Ripresa locale dei pin U4.1–6, quattro raccordi in rame F.Cu compresa la sostituzione di VCCA_1V8. Riposate le passanti di PMIC_SDA, VCCA_1V8, +3V3_SYS e GND con diametri invariati. Nuovo ritorno da L2 a L3 collegato alla passante GND a ovest di U4. Riferimento C2 invariato.

Il passaggio sud evita il banco B a nord. Aggiunge tre intervalli centrali, da 123 a 126. Il riempimento precedente perde 3,092 mm² su L2 e 25,762 mm² su L5. Riesaminare la continuità dei piani, la lunghezza di alimentazione e gli accoppiamenti riportati nello [studio](studio.json). Il [controllo geometrico](process.json) distingue i bordi dei fori dal filtro conservativo dei dischi. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.
