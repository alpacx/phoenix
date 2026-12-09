# I2C0-U10-PULLUPS-MAC

Esito negativo nel perimetro prenotato in `4a423a39`. Padre `layout-c1612-r1503.json`, SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Restano 287 aperture, con 0 chiusure ammissibili e 0 adottate. Il replay combinato server già registrato come integrato è escluso da questa prova.

| Raccordo | Partenza F.Cu, mm | Destinazione F.Cu, mm |
|---|---|---|
| SDA | U10.B1 (60,60; 22,40) | R415.1 (74,49; 33,00), già unito a R417.2 |
| SCL | U10.A3 (59,80; 22,80) | R414.1 (77,99; 30,00), già unito a R416.2 |

R414 e R415 sono i resistori in serie verso PMIC_SCL e PMIC_SDA. R416 e R417 sono i pull-up. La prenotazione lascia fissi U10, PHY e alimentazioni. Esclude il corridoio MDC/reset del server, comprese le proiezioni di fori e antipad.

Il controllo positivo ha rimosso virtualmente il segmento SDA noto e ha ritrovato il collegamento R415.1–R417.2 su F.Cu in 0,999 mm. La ricerca da U10 usa il router del repository con griglia 0,05 mm, margine aumentato a 8 mm, traccia e clearance da 0,20 mm e quattro strati ammessi. Con i keepout della prenotazione restituisce 0/2. Tempi rilevati sul Mac di 0,60 s per il controllo e 2,22/2,54 s per SDA/SCL.

La prova fisica di escape ha separato l'uscita a est su F.Cu dall'accesso a una via passante da 0,45/0,20 mm. La griglia da 0,025 mm trova dieci punti di contatto per land e 80 punti liberi sul fronte orientale a x≥66,25 mm. Nessuno di questi punti è raggiungibile dai land. Nella finestra di lancio x59–66,4 y22–24 mm non emerge alcun centro via ammissibile, anche azzerando per diagnosi la guardia di 0,70 mm sui riferimenti estranei e conservando i vincoli di rame e foro. Le due prove locali hanno richiesto 0,79 e 0,77 s. Lo spostamento dei soli resistori lontani lascerebbe il blocco all'uscita di U10. Una ripresa richiede una nuova delega per orientamento/fanout di U10 o un corridoio diverso, con ripristino delle alimentazioni, dei ritorni e verifica del budget capacitivo.

Il DRC nativo del padre ricaricato confronta tipo, severità, UUID e posizione. La verifica del selettore USB esegue refill su un PCB temporaneo, ricarica e controlla 921 coppie pregresse e quattro USB. Il rapporto include lo stato dei singoli raccordi I²C sul padre. I risultati riguardano il perimetro, il modello di clearance e le griglie provate. Sul PCB di lavoro non è stato applicato alcun delta, quindi non esiste un candidato da qualificare per capacità o ritorni.

Per riprodurre da questo feature con KiCad 10.0.7 ARM64 e il Python incluso, eseguire `hardware/phoenix-g1/migration-rk3562/review/i2c0-u10-pullups-mac/reproduce.sh` e confrontare il JSON con [evidence.json](evidence.json).
