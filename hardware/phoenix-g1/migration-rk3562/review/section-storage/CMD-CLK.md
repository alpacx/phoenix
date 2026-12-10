# SECTION-STORAGE · EMMC-CMD-CLK-PAIR-A

**Sospeso.** Sul padre restano 19 aperture STORAGE e 287 globali su 189 reti. La ripresa chiude 0 collegamenti in copia e 0 adottati. Il combinato di controllo C8001 + USB è stato rigenerato in una directory privata e verificato dopo refill e reload.

## Registro e confini

Il BACKLOG operativo e `origin/hardware` coincidono a `476340ca9ce999d09444a7dd1b9bc0471bb9705e`. La nota assegna priorità a EMMC-CMD-CLK-PAIR-A a phoenix-server su `feature/section-storage`. I lock SECTION-STORAGE e zona-sezione-STORAGE confermano titolare, worktree e padre `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`. SHA-256 manifest `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`, PCB `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Verificati KiCad 10.0.7, spazio per le copie e assenza di editor PCB locali prima del replay. Il lock zona-U1-escape è di codex-root, comprende U1 su tutti gli strati e il BACKLOG richiede un accordo con MEM prima del rame FLASH in quella zona. Il registro lascia aperta anche la finestra C6/E7. Le prenotazioni STORAGE e FLASH-C2/C4 hanno ambiti distinti.

Manca quindi la disponibilità dell'intero corridoio da M25/M26 a M5/M6 e degli oggetti estranei indispensabili a varianti locali. Nessun oggetto è stato rimosso per l'ipotesi CMD/CLK. Il confronto A/B fisico riguarda il controllo già autorizzato C8001, con e senza USB. Lo screening della riapertura legge il padre, con tutte le riserve concorrenti conservate.

## CMD e CLK sul padre

| Rete | Estremi e XY in mm | Aperture |
| --- | --- | ---: |
| EMMC_CMD | U1.M26 (49; 19), R8002.2 (45,99; 2), U8001.M5 (36,75; 6,75) | 2 |
| SOC_EMMC_CLK | U1.M25 (48,50; 19), R8004.1 (49,01; 19) | 1 |
| EMMC_CLK | R8004.2 (47,99; 19), U8001.M6 (37,25; 6,75) | 1 |

La topologia del padre mostra R8002 come pull-up da EMMC_CMD a EMMC_IO_1V8, mentre R8004 è in serie fra le due reti CLK. Le tre reti di segnale hanno zero piste e zero vie dedicate. R8004 è isolato su entrambi i pad. R8002.1 ha il raccordo B.Cu da 0,20 mm `0f9d3008-ffab-467d-ab0f-aa63608b6c6f` da (47,01; 2,30) a (46,20; 2,70), parte del gruppo VCCQ con 14 pad. Una riposa deve preservare quel gruppo e mantenere il lato SoC del CLK corto con il suo riferimento. Il precedente modello `44d99e1` fornisce budget condizionati per CMD, CLK e STRB. In assenza di piste dedicate ancora da posare, mancano lunghezze e ritardi finali misurabili. [Inventario UUID e XY](cmd-clock-inventory.json)

Lo screening storico di fuga su PCB `4434879e…` e la ripresa corrente coincidono nel metodo e nell'esito con rame fisso. Il replay corrente usa pista 0,20 mm, PTH 0,45/0,20 mm, passi da 25 µm, cammino fino a 6 mm e proiezioni degli ostacoli sui sei strati. Zero siti passano il filtro nei 27 lanci. Per M25, M26, M5 e M6 la massima portata radiale geometrica osservata è rispettivamente 0,410, 1,167, 0,106 e 1,336 mm. Il modello non misura la continuità del riferimento di un futuro percorso o la tolleranza CAM. [Risultati geometrici](cmd-clock-fixed.json)

Per una variante distinta dal solo spostamento dei passivi, M6 offre il punto (37,425; 7,200) mm, con il solo tratto RESET_N su In3 `84b1f29e-bcea-4b60-9b77-8e69903c2176` rilevato come ostacolo dal filtro. Il centro ipotetico passa a 0,888 µm dall'asse del tratto da 0,20 mm. La distanza rame–rame è negativa di 324,112 µm considerando la corona da 0,45 mm. Anche il foro nominale interseca il tratto. L'altro punto a (37,275; 7,175) mm interseca lo stesso tratto e incontra la PTH RESET_N `afb4c3cc-707d-4119-9432-7198349c7167`. Nessun rilascio del ramo RESET_N per questi XY è registrato. M5 e i due lanci sul SoC conservano ostacoli multipli indipendenti. [Oggetti RESET_N](cmd-clock-inventory.json)

Il tratto RESET_N si estende da (36,50; 7,30) a (44,90; 6,40) mm e appartiene al gruppo U8001.K5–R8003.2. La finestra FLASH C2/C4 termina a x39 mm, ha una delega specifica per VDDI e appartiene a un altro worktree. Il controllo dei processi locali non basta a confermare la disponibilità esclusiva del percorso di ripristino oltre quella finestra. Per questo la prova di rimozione resta bloccata prima del rame.

Il controllo successivo riguarda un ostacolo distinto sul lancio D0 da U8001.A3. Per la PTH di prova Ø0,45/0,20 mm a (35,50; 12,75) mm, la distanza nominale dal tratto LCD_BL_PWM F.Cu è 52,574 µm rame–rame, con un deficit di 147,426 µm rispetto a 0,20 mm. La distanza nominale foro–rame è 177,574 µm. Il tratto appartiene al gruppo già chiuso R1801.1–U1.L1, sotto riserva IO. Anche questo controllo è geometrico, con tutti gli oggetti fissi. Una prova A/B con rimozione richiede delega IO per lo specifico UUID, disponibilità della finestra di ripristino e verifica di R1801.1–U1.L1 dopo refill e reload. L'uscita J25 richiede inoltre un accordo separato sull'escape U1. [Geometrie e gruppi fisici](cmd-clock-inventory.json)

## Classificazione del corridoio

| Gruppo | Aperte | Esito |
| --- | ---: | --- |
| CMD M26–R8002.2–M5 | 2 | Bloccato. A M26 ostacoli combinati EXP_I2C_SCL e +3V58_WIFI nel campo U1. A M5 conflitto con VCCQ, RESET_N, land vicini e LCD_BL_PWM. La riposa richiede il ripristino del pull-up su VCCQ. |
| CLK M25–R8004.1 e R8004.2–M6 | 2 | Bloccato. Termine sorgente nel campo U1 condiviso. M6 richiede finestra e ripristino RESET_N per l'ipotesi identificata. |
| STRB H5/R8005.1–L26 | 1 | Bloccato. Tronco eMMC presente. L26 ha zero siti PTH nel campo U1 e richiede una finestra di uscita con riferimento. |
| D0 A3/R8001.2–J25 | 1 | Bloccato. J25 resta nel fanout riservato. L'ipotesi distinta a (35,500; 12,750) mm da A3 incontra LCD_BL_PWM F.Cu `7aa3cff4-dac5-4612-a6f0-a547e9eb32a9`. Gli altri siti diagnostici coinvolgono EXP_GPIO1, MEM o GND. Si conserva il ramo In2 esistente. |
| D1 A4–J26, D2 A5–H25, D3 B2–K27, D4 B3–K26, D5 B4–K25, D6 B5–H26, D7 B6–H27 | 7 | Bloccati. Zero siti PTH per tutti i lanci provati su entrambi i lati. I lanci SoC appartengono all'escape condiviso. |
| VCCQ C6–gruppo C8003/P3/P5 | 1 | Bloccato. Zero siti dalla geometria fissa. Il riassetto B.Cu richiede l'accesso circoscritto al ritorno E7, con interfaccia C2/C4 preservata. |
| VCCQ U1.1F14–R8001.1 | 1 | Bloccato. Zero siti dalla geometria fissa e accesso condiviso con U1/PWR. |
| VDDI C8001.1–C2 | 1 | Bloccato. Il collo da 0,0571 mm è inferiore a 0,20 mm e la via centrata dà 0,150 mm di distanza rame contro 0,200 mm. Il controllo C8001 conserva i ritorni e lascia aperto C2. |
| GND C4, N2, N5 | 3 | Bloccati. Geometria BGA e distanze su via a land richiedono una transizione compatibile con il processo e In4. |
| RESET_N K5–R8003.2, VCC, gruppo VCCQ già cablato e ritorni C8001.2 | 0 | Verificati dopo refill e reload. Continui RESET_N, sette raccordi VCC, quattro raccordi VCCQ da C8003.1 e otto ritorni di C8001.2. |

Le coppie pregresse (921), le quattro USB, i gruppi fisici (899 sul padre STORAGE e 900 sul padre con USB) e i poligoni GND In1/In4 sono conservati nel confronto con i rispettivi padri. Zero connessioni perse o ripristinate nel delta CMD/CLK, zero nuove chiusure. Nei due controlli A/B si conservano tutte le 121 firme DRC per tipo, severità, UUID e XY. I dati del controllo C8001 e i coupon respinti sono separati dalla ripresa CMD/CLK. [Replay A/B](RESUME.md) · [Confronto delle partizioni](cmd-clock-groups.json)

## Riproduzione

Dalla radice del checkout, con KiCad CLI/pcbnew 10.0.7 e jq. Per wrapper esterni usare le variabili indicate nel rapporto di ripresa.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/section-storage
bash "$r/cmd_clock_replay.sh" "$(mktemp -d)"
```

La riesecuzione integrale in una nuova directory privata con KiCad 10.0.7 ha rigenerato byte per byte inventario, screening, partizioni e `resume-evidence.json`. Il PCB padre è rimasto identico dopo refill e reload. Il replay ha richiesto circa 0,05 ore di tempo trascorso. Per le ipotesi CMD/CLK e D0 non ci sono state ore di posa CAD. Le ore complessive di analisi attiva non sono state rilevate. La qualifica SI/PI, CAM e fisica resta aperta.

Al nuovo controllo il checkout operativo e `origin/hardware` coincidono a `4c57f0727fc0b2a9f20855304f8521a96aeb2f62`. Le righe STORAGE e MEMORY confermano le rispettive assegnazioni e l'hash del manifest coincide con quello del padre archiviato. Le evidenze e il registro operativo restano nei rispettivi checkout.
