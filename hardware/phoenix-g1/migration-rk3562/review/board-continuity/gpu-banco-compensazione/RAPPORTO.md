# Compensazione GPU sul banco C432–C442

R422.1 e C452.1 si innestano direttamente sul tronco F.Cu di C432.1–C442.1. Dopo refill e reload, la sola fusione fra gruppi di pad riduce le aperture da 233 a 232 su 172 reti. Il selettore conserva quattro coppie USB e le 121 firme DRC del padre, compresa la posizione di ciascun oggetto. [Verifica nativa](verifica.json) · [Delta DRC](drc-delta.json)

Il replay parte da `layout-auto-233-9d75afa1.json` in `da0b6408d71805e0490d65a8e26252a536d276c3`. Prima del trasferimento controlla sul padre l’isola di ciascun pad, gli UUID e la geometria dei 33 segmenti e delle quattro PTH del lotto privato GPU. R422 e C452 ruotano di 90° e si affiancano sul fronte, con centri (72,500; 6,200) e (73,600; 6,200) mm. I pad 1 si sovrappongono al rame del tronco per 0,286 e 0,300 mm². Una pista da 0,250 mm lunga 1,1004 mm collega i due pad 2.

| Misura sul candidato ricaricato | Risultato |
| --- | ---: |
| Rame estraneo più vicino a R422.1, via +3V3_IO | 258 µm, residuo +58 µm |
| Foro più vicino al rame modificato | 543 µm, residuo +293 µm |
| Distanza tra courtyard R422 e C452 | 180 µm |
| Minimo verso il courtyard di J3 | 830 µm |
| Rame nuovo fuori dal riferimento In1 | 0 mm² |
| Recupero di GND per ciascuno dei piani In1 e In4 | 2,289 mm² |

Il controllo conserva i ritorni C432.2 e C442.2 verso U4.69. Resta aperto il collegamento VDD_GPU_COM a U4.8, come quello del banco a L402.2. La stabilità dell’anello richiede il circuito completo e la qualifica elettrica. SHA-256 PCB `0bb10da7a56a8ee39388023d256cc093ded645d2999b6341bcbe3bff0e1c7146`. [Misure per oggetto](margini.json) · [Replay](../replay-gpu-banco-compensazione.sh)
