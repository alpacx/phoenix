# Phoenix HDI · PMIC_INT_N

U4.7 raggiunge la rete di U1.AF22 e R413.2. Restano PMIC_SW3 e VCCIO_SD. Sono state ricaricate 1.208 coppie, incluse le 1.207 pregresse, e quattro coppie del selettore USB. Unica firma via_dangling invariata. Il riferimento locale di U8001.C2 resta invariato. DM1_B su L4 conserva 0,262184 mm.

## Verifiche geometriche

Il [ramo di interruzione](studio.json) misura circa 41,378 mm dal centro del pad alla derivazione, pari a 248,267 ps XY più 4 t12 e 6 t23. La riposa aggiunge due microvie L5–6 su VCCA_1V8 e due ritorni GND L2–3. Restano 127 intervalli L3–4. Le 441 vie di massa sono connesse. La perdita di proiezione è 5,306 mm² su L2 e 1,421 mm² su L5. Il [controllo tra bordi foro](process.json) è separato dal filtro fra dischi.

## Riesame fisico

Controllare il ramo di PMIC_INT_N, i ritorni, le partenze di SDA, GPU e alimentazioni, il passaggio sotto GPIO, le transizioni vicino a C466 e la riserva H8101. I raccordi su U4 sono sagome di rame, circa 0,120 mm su sei uscite. In particolare verificare il raccordo SW2 da circa 0,150 mm esteso per circa 1,8 mm dal centro del pad, la corrente, il riscaldamento e il disturbo di commutazione. Restano margini inferiori al micrometro. Verifiche SI/PI, CAM e meccaniche aperte. Stack nominale da 1,6 mm non qualificato. Solo sviluppo.

Minimi continui sul rame modificato di 0,200018 mm fra bordi di rame e 0,250099 mm fra foro e rame estraneo. Minimo tra bordi dei fori modificati e gli altri su strati comuni 0,293877 mm. Margine alla riserva di H8101 di soli 0,003233 mm su SDA. Il filtro fra dischi passa da 330 a 331 segnalazioni. Nessuna nuova coppia segnalata in proiezione fra strati disgiunti. Rivedere gli angoli di 84,139° su VCCA_1V8 e 86,404° su GND.
