PRONTO  
SDA U1.AE23–U10.B1–R415.1 e SCL U1.AG23–U10.A3–R414.1 verificati con KiCad. Quattro aperture confermate, zero chiusure fisiche nel lotto in sola lettura.

- **Pull-up da 2,2 kΩ da tenere come candidati.** Con deviazioni e 10 pF per pin, la salita 30–70% è di 94–95 ns su SDA e 92–97 ns su SCL. La capacità ancora aggiungibile è di circa 352 pF su SDA e 351–353 pF su SCL a 100 kHz, e di 104 pF su SDA e 103–105 pF su SCL a 400 kHz. Lo scenario a carico alto supera 300 ns su entrambe le linee.
- **Condizioni elettriche aperte.** Per rispettare l’obiettivo prudenziale di 400 mV sul bus durante l’ACK, U4 deve scendere a circa 365 mV a 1,44 mA. Resta aperto anche il collegamento da U4.31 all’isola +3V3_PMU dei pull-up.
- **Verifiche riprodotte su copia privata.** Hash del checkpoint e del padre verificati, 121 firme DRC coincidenti, 917 coppie del layout e quattro del selettore USB confermate. La seconda esecuzione ha prodotto lo stesso JSON byte per byte.

Consegna locale, senza commit o push. [Relazione e riproduzione](/home/francesco/.local/state/phoenix-queue/jobs/feature/i2c0-cap-and-pullup/hardware/phoenix-g1/migration-rk3562/review/i2c0-cap-and-pullup/README.md) · [Evidenza JSON](/home/francesco/.local/state/phoenix-queue/jobs/feature/i2c0-cap-and-pullup/hardware/phoenix-g1/migration-rk3562/review/i2c0-cap-and-pullup/evidence.json)