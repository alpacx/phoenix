# Clock eMMC fra M25 e R8004.1

Dal padre adottato layout-auto-253-d805d9ce.json il collegamento U1.M25–R8004.1 porta il PCB a 252 aperture su 179 reti. Il replay ricarica il PCB e verifica 958 collegamenti, le quattro coppie USB pregresse e il confronto DRC per oggetto. Restano 121 segnalazioni di via pendente già presenti. SHA-256 del PCB `1a0ede8c0cb57075cb384555ed00b669e8fc2bb015d7b111163504ae3efafe8d`.

Le piste da 0,20 mm misurano 0,457 mm sul fronte e 0,517 mm sul retro. Il piano GND copre entrambe fuori dall'apertura della via. La via di ritorno dista 0,661 mm da centro a centro. Il contatto alle estremità regge un'erosione di 99 µm. Il ramo di carico da R8004.2 a U8001.M6 resta aperto. La misura riguarda il rame disegnato e non qualifica il canale eMMC in alta velocità.

Sulle tre vie controllate restano 2,30, 13,26 e 8,14 µm oltre il limite foro-rame più vicino. La distanza minima fra i courtyard mossi e i vicini è 24,97 µm fra C1634 e C1618. Alcuni tratti raggiungono esattamente il limite nominale. Servono tolleranze di fabbricazione compatibili prima del rilascio.

Sul rame vicino, SPI CLK si accorcia di 0,171 mm, CS di 1,739 mm e I²C SCL di 0,180 mm, a parità di superficie senza riferimento. La superficie senza riferimento cresce di 0,000389 mm² su +3V58_WIFI e 0,000023 mm² su +3V3_IO. Le misure per oggetto e per strato sono in [rame.json](rame.json) e [ritorni.json](ritorni.json).
