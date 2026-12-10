# SECTION-STORAGE · esito sospeso

La [riposa della PTH di D0](d0-pwm/README.md) accorcia di 8,540 mm il ramo A3–R8001.2 sul combinato privato. Il PWM di R1801.1 raggiunge U1.L1. Restano 19 aperture STORAGE, compresa J25.

La [ripresa del reset su In3](reset-in3/README.md) verifica la riposa K5–R8003.2 e documenta separatamente l’accesso M6, con zero chiusure STORAGE.

La prova del trasferimento RESET_N su In2, con taglio, ripristino e combinato USB, è documentata nel [lotto RESET_N–M6](reset-in2/README.md).

La riapertura ha verificato i lanci CMD/CLK sul padre e riprodotto il combinato C8001 + USB. [Esito CMD/CLK](CMD-CLK.md) · [Riscontro separato MEMORY F3](MEMORY-F3-REPLAY.md)

La [ripresa](RESUME.md) documenta altre pose di C8001 e un nuovo combinato privato con USB.
**Saldo sul candidato verificato: 0 chiusure (287 → 287 su 189 reti). Saldo adottato: 0.**
La riposa diagnostica di C8001 supera le verifiche di conservazione anche in combinazione con il selettore USB. Restano aperte le 19 unioni della sezione. Ore effettive CAD non rilevate.

## Presa in carico e confini

Il registro operativo e il riferimento locale `origin/hardware` coincidono alla prenotazione `7dd9a0dd4138b018b25824b10686e0290630312f`. Quel commit aggiunge soltanto la riga del lotto rispetto al padre `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. Entrambi i lock `SECTION-STORAGE` e `zona-sezione-STORAGE` indicano `phoenix-server`, questo padre e il worktree `feature/section-storage`. Il manifest [C1612 + R1503](../../experiments/phy-power-parallel/layout-c1612-r1503.json) ha SHA-256 `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`; il PCB archiviato ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il materiale sparso è stato ricostruito da Git nella copia privata.

La delega storica VDDI permette le prove x29–39 / y5–15 mm su B.Cu e In3.Cu, con In1/In4 solo per refill. La riposa interessa soltanto C8001 e il suo raccordo GND `4f8427f4-8385-4701-aae6-fa62d09d4ee2`. La posa mantiene orientamento e lato di C8001. Il replay controlla per UUID che C8001 e il raccordo GND siano gli unici oggetti di piazzamento o rame variati dal delta. Land, fori meccanici, contorno, stack e regole sono fissi. Le prove PTH sono diagnostiche e includono gli ostacoli degli strati attraversati. Il registro conserva le riserve FLASH, MEM, IO, PWR e l'escape U1. La richiesta C6/E7 è ancora aperta, come il coordinamento del fanout U1 con MEM. La prenotazione del lotto non scioglie quelle sovrapposizioni.

## Classificazione completa

I raggruppamenti fisici, gli estremi DRC con UUID e XY, i land adiacenti e le geometrie dei delta sono riproducibili in [evidence.json](evidence.json).

| Gruppo | Aperture | Esito |
|---|---:|---|
| VDDI C8001.1–U8001.C2 | 1 | **Bloccato.** Il rombo di land a passo 0,50 mm lascia 0,0571 mm di larghezza utile con distanza 0,20 mm. La pista minima è 0,20 mm. La PTH centrata lascia 0,150 mm contro 0,200 mm richiesti. Superficie, transizione centrata e posa con transizione sfalsata chiudono diagnosticalmente C2 e introducono corti. |
| GND U8001.C4/N2/N5 | 3 | **Bloccato.** Stesso limite geometrico sui quattro land a croce. Le tre PTH centrate producono 12 nuove firme, comprese tre di corto. Serve una transizione qualificata compatibile con In4 e con i land attuali. |
| VCCQ locale, U8001.C6 e gruppo C8003/P3/P5 | 1 | **Bloccato.** Il riassetto B.Cu presso E7 richiede la finestra e la delega per UUID previste nel registro. Va ripristinato il ritorno E7 e preservata la riserva C2/C4. Il ramo N4–R8006.2 è già nel gruppo principale. |
| VCCQ lato U1.1F14–R8001.1 | 1 | **Bloccato.** L'innesto interseca l'interfaccia del banco I/O e l'escape U1. Manca una finestra di lancio e ritorno concordata con i titolari U1/PWR. |
| CMD R8002.2–U8001.M5 e U1.M26–R8002.2 | 2 | **Bloccato.** Il lancio M5 contende RESET_N e VCCQ M4/P3/P5. Lo screening storico del socket riporta zero siti PTH, raggiungibilità 0,180 mm. Sul lato U1 manca coordinamento con MEM per il lancio dal pad M26. |
| CLK U8001.M6–R8004.2 e U1.M25–R8004.1 | 2 | **Bloccato.** Il precedente screening a geometria fissa trova zero siti PTH sia presso M6 (ostacoli RESET_N/LCD_BL_PWM) sia presso M25 (escape U1). L'uscita e la terminazione richiedono un corridoio concordato per mantenere ritorno e geometria insieme a CMD/STRB. |
| STRB, gruppo U8001.H5/R8005.1–U1.L26 | 1 | **Bloccato.** Il ramo lato eMMC è presente. Il lancio da L26 interessa l'escape condiviso e il riassetto storico interferisce con EXP_I2C_SCL/+3V58_WIFI. Nessuna delega registrata per quel ripristino. |
| D0, gruppo U8001.A3/R8001.2–U1.J25 | 1 | **Bloccato.** Il ramo In2 esistente è interfaccia dell'incrocio MEM; i segmenti `53535aa0-ff55-4a98-9cc7-bad4ee403056` e `77b081d0-83f8-431d-8176-1eb988f066b3` restano fissi. Il lancio J25 è nell'escape riservato. |
| D1 A4–J26, D2 A5–H25, D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26, D7 B6–H27 | 7 | **Bloccato.** Ciascuna coppia arriva a un pad U1 isolato nel fanout riservato. B2/B4/B6 sono inoltre land adiacenti ai lanci C2/C4/C6. Serve un perimetro di attraversamento coordinato prima di riposare le uscite. |
| RESET_N U8001.K5–R8003.2 | 0 | **Verificato.** Coppia presente e preservata dopo refill e reload, anche con USB. |
| VCC eMMC 3,3 V | 0 | **Verificato sul padre.** C8007/8/9.1 e R8007.2 sono nello stesso gruppo di E6/F5/J10/K9. Il lato di alimentazione del ponticello resta fisso. |
| Ritorno C8001.2 al gruppo GND esistente | 0 | **Verificato.** Otto pad eMMC raggiunti, anche dopo la riposa e nel combinato USB. |

Gli esiti storici di CMD/CLK sono riferiti alla geometria dichiarata nei rispettivi JSON e non sono nuovi replay sul padre. I blocchi per sovrapposizione sono limiti del mandato corrente, senza inferenza di impossibilità geometrica. Restano aperte le misure fisiche d'integrità dei segnali, risposta VDDI e qualifica CAM.

## Prove sulla copia

| Ipotesi | Firme aggiunte/rimosse | Aperture diagnostiche |
|---|---:|---:|
| Uscita C2 su B.Cu da 0,20 mm via (34,50; 12,00) | 8 / 3 | 286 |
| C2 con PTH Ø0,45/0,20 mm e ramo In3 | 8 / 3 | 286 |
| Posa C8001 a (30,45; 13,55), GND raccordato allo stesso estremo | 0 / 0 | 287 |
| Posa (30,45; 13,35) e via C2 sfalsata a (35,175; 11,325) | 25 / 3 | 286 |
| PTH centrate C4, N2, N5 | 12 / 0 | 284 |
| Posa C8001 a sud + selettore USB | 0 / 0 | 287 |

I coupon con corti sono esclusi dal combinato. Il replay ricarica tutti i file dopo refill e verifica le 921 coppie pregresse (917 + quattro C1612/R1503). Nei due casi USB verifica anche le quattro coppie del selettore. Il confronto DRC include tipo, severità, UUID e XY. Il confronto dei piani usa la rappresentazione dei poligoni riempiti, con il padre USB come riferimento per il combinato. Il PCB adottato, il registro e i lock restano intatti.

## Riproduzione

Dalla radice del checkout, con KiCad CLI e Python pcbnew 10.0.7:

```sh
bash hardware/phoenix-g1/migration-rk3562/review/section-storage/replay.sh
```

Il comando stampa la directory privata, risolve i riferimenti libreria a partire dall'archivio Git e scrive i PCB, i DRC e `evidence.json` in quella directory. `KICAD_PYTHON` permette di scegliere l'interprete con pcbnew. Nei coupon respinti KiCad può scegliere un land diverso fra ostacoli equidistanti; confrontare anche tipo di violazione e pad, oltre alle firme del replay conservato.
