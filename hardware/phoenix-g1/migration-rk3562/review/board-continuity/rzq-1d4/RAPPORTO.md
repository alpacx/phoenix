# DDR_RZQ fra U1.1D4 e R1503.1

Padre 7a7662ed7280e8394d0fb10d1f338988c26cadf5, layout-auto-152-c0b71a5d.json (SHA-256 32e55a989292755af50310aec7b0dbbdfd9d8d1cc9c80b3c9d078bf9d4ad9f1d). PCB padre c0b71a5d3e9dc0749fc266d9b8effdb5b3520a7cd45048d8f2325583e7aff634. Copia b2a11598c00b9c7e05ac2795d2aacd9f275dca433de893a4b7f21c9fe5c735ee.

R1503 passa sul retro sotto U1 con presa su +1V1_LPDDR4 esistente. RZQ percorre 0,912464 mm di piste da 200 µm e un foro passante 450/200 nella posizione libera accanto a 1D4. C1608 ruota di 18° e conserva i due rami CPU. Scartata la traslazione parallela che richiedeva un foro nella piazzola VCCA. La via VCCA originaria resta fissa.

## Margini dopo ricarica

Gerber ed Excellon in margini.json, distanze in µm. Residui minimi 8 fra VCCA e R1503, 11,604 pista–foro, 12,106 fra D0 e RESETN oltre i 76,2 sperimentali DDR. Sui due fori modificati anello radiale 125, minimo 9 oltre isolamento anello, 0,499 oltre isolamento foro sul piano, 130,408 oltre distanza fra fori. Oltre i 100 verso land della stessa rete restano 7,038 sul foro GND e 26 su RZQ. Courtyard C1608–C1602 30,117 e R1503–C1608 148,521.

315 vie comuni, nessuna distanza pregressa alla massa più vicina aumenta. RZQ a 1,708 mm dalla via GND. In1 e In4 perdono 0,388165 mm² ciascuno, solo RZQ sopra la perdita, nessuna scopertura fuori dagli antipad propri sui tratti e pad modificati. VCCA passa da 300 a 200 µm nel passaggio a nord di R1503 e cresce di 1,039 mm. GPU conserva 400 µm e cresce di 1,375 mm. D0 cresce di 0,161 mm e RESETN di 0,107 mm. Verificare corrente, caduta, impedenza, temporizzazioni, calibrazione DDR e assemblaggio prima della produzione.

Replay dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rzq-1d4.sh

151 aperture su 137 reti. 437 → 436 gruppi. 1058 coppie pregresse e una nuova, 2037 controlli, quattro USB, tre tagli indipendenti, 121 firme DRC invariate per oggetto. Regole, progetto e tabella delle librerie invariati.
