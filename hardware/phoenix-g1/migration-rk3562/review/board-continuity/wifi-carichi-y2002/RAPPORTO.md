# Quattro chiusure sui quarzi

Padre layout-auto-215-381b7b63.json in bc1de7a312fbaeabaf9ee0f01f617565465a6b0f. Dalla root con TMPDIR impostata eseguire bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-wifi-carichi-y2002.sh. SHA-256 656c0ff0e73f6a5eb3c0e4ec87220a57fe09ef3a36b209a25346f38b118b5b26.

Il replay cumulativo riposiziona R1501 e R1502 a ovest di Y1, conserva XOUT24M e devia LCD_CS_N. Chiude C1501.1–R1502.2 e Y2002.3–R2004.2 su F.Cu da 0,20 mm. R2004 verticale a (42,07 / 31,91) libera il courtyard di L2201. PMIC_INT_N devia su F.Cu, EXP_I2C_SDA su In3. La via GND da (41,4 / 32) passa a (41,25 / 32,04). La nuova via GND a (42,18 / 34,02) ripristina la vicinanza del ritorno per SCL e PMIC_INT_N.

C2008 passa da B.Cu a F.Cu a (39,10 / 32,56). C2008.1 raggiunge Y2002.1 con 1,855 mm di pista senza via. C2008.2 raggiunge la via GND esistente a (39,10 / 33,30). Rimossa la vecchia pista posteriore di massa, conservata la cucitura. Sul nuovo ramo WIFI_XIN restano 177,084 µm verso rame e 277,084 µm verso foro estraneo. Verificare il cambio lato in assemblaggio.

C2009 passa sul fronte a (42,32 / 28,39). C2009.1 chiude WIFI_XTAL_OUT con Y2002.3 e R2004.2. Dalla diramazione a C2009 sono 1,504 mm senza via. C2009.2 usa la massa a (42 / 27,4). Controllare entrambi i cambi lato in assemblaggio.

Le vie EXP_I2C_SDA e WIFI_HOST_WAKE passano a (41,56 / 28,72) e (41,08 / 28,15). Le aree di riferimento perse su In1 e In4 sono 0,266393 mm² per piano. Le sole quattro intersezioni con piste ricadono entro 0,430 mm dal centro della rispettiva via sulla stessa rete. Il replay verifica gli estremi per UUID, i raggi in launches e la copertura fuori dagli antipad. Nessuna intersezione con piste di altre reti o land.

211 aperture su 171 reti. Solo le quattro fusioni previste, 1203 controlli compresi 995 pregressi del manifest, quattro USB separati. 121 firme DRC invariate per oggetto. Regole, progetto e tabella librerie invariati. Nessun ritorno più lontano, copertura integrale fuori dagli antipad propri.

Residui minimi in µm sul rame modificato, da margini.json

- Pista–rame 13,198 e pista–foro estraneo 110.
- Corona–rame 15,412 e foro–rame estraneo 96,717.
- Land–foro 9,249 su C2009.2 verso GND di pari rete (109,249 µm effettivi). Su reti estranee restano 100,084 µm. Foro–foro 295,184.

Persistono i margini ereditati PMIC_SDA di 10 e 2,134 µm su rame e foro. Restano aperti i rami verso U1 e U25, la verifica elettrica dei carichi, la qualifica degli oscillatori, SI e CAM.
