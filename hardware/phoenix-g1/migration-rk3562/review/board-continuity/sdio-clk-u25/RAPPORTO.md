# Clock SDIO da U1.U25 a U25.17

Padre 7c22b991f8dd, layout-auto-185-97b6459b.json. SHA-256 PCB 77b56de73a357f0f02694869f48923e48480f507223e9cd265c872e3d4b31a50. Riprodurre dalla radice con bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sdio-clk-u25.sh e TMPDIR impostata.

184 aperture su 160 reti. Unica fusione CLK, 1025 coppie precedenti e una nuova, 1407 controlli compresi quelli locali. Invariate 121 firme DRC per oggetto anche dopo sovrapposizione USB con quattro coppie. Progetto, regole e tabella invariati.

CLK largo 200 µm su F, B, In2, In3 e B, quattro vie 450/200 µm. Lunghezze planari complessive in mm senza barilotti, incluse derivazioni. CLK 16,431, CMD 16,874, D0 18,415 e D1 17,464. D2 aperta. Riposizionati C1606, C1612, C1625, C1681, C1682, R1002, R1602, R2011 e Y2001. I dettagli dei 26 net e delle modifiche sono in margini.json. Rimossa una via LPO e riposizionate 14 vie.

## Margini residui

Le 302 vie GND comuni ai piani restano connesse. Nessun aumento della distanza dal ritorno più vicino sulle vie conservate. Per CLK dal SoC al modulo le distanze sono 2,496, 1,990, 1,298 e 1,862 mm. Nessuna perdita di riferimento sui segnali fuori dagli antipad propri. Area senza riferimento dei gruppi misurati in mm², +5V_MAIN In3 da 4,207 a 4,191, VDD_LOGIC da 0,470 a 0,452 e GND B da 0,367 a 0,362. L'erosione conserva 99 µm di raggio su CLK e sense CPU, 149 su USB analogico, 524 su alimentazione PHY e 399/499 sui due rami 5 V.

Gerber ed Excellon danno per CLK almeno +5,192 µm sugli anelli e +4,735 sul foro rispetto alle piazzole. Via GND AB25 a 106,834 µm dal pad. Altre riserve strette in µm, via 0b2e995e +1,085, CPU_FB_SENSE +2,664, courtyard minimo 2. Restano a limite nominale il tratto iniziale CPU_BUCK_EN accorciato e gli anelli decd2621. Sulla via VDD_CPU 09aa3e80 preesistente il foro resta a 50,780 µm dalla piazzola omonima (−49,220 rispetto all'obiettivo prudenziale di 100). Su entrambe le vie CPU sono stati rimossi solo anelli inutilizzati, senza spostare fori o piazzole. Richiesta verifica CAM. Restano aperte qualifiche SI, temporizzazioni SDIO, corrente, termica e produzione.
