# SECTION-PERIPHERALS · UART-SERVER-SOLO-A

**Sospeso.** Sul checkpoint C1612 + R1503 restano 287 aperture su 189 reti. La copia di controllo e il combinato con il selettore USB mantengono lo stesso saldo. Chiusure candidate 0, chiusure adottate 0.

## Presa in carico e confini

Il BACKLOG operativo coincide con quello di `origin/hardware` a `899f8cff4e382923a098f09276879fb213ee5ce5`. La riga PERIPHERALS assegna al server il corridoio UART e il subentro parziale IO. Il feature è a `a6e7287aca67ea84eb640c4fd88f6e9feec6b19a`, discende da `d58ae00d82fba4075fb081b37c9e76901c53d155` e conserva il PCB del padre con SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. I lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS concordano su phoenix-server e sul checkpoint del registro `8e98182488186d3ba50eff408b5929f01bd9219c`. STORAGE risulta sospesa e assegnata allo stesso server. Il lock storico IO resta di codex-root e il suo worktree risulta assente. Prima del replay erano disponibili KiCad 10.0.7 ARM64 e oltre 5 GB di spazio. Il controllo locale non ha rilevato editor o altri worker CAD attivi.

La ricerca in sola lettura segue la coppia TX/RX dalle due finestre locali, U1 x47,8–51,0 y22,2–25,2 e J3 x67,7–70,5 y0,5–5,4 mm. La fascia x47–70, y0–23,6 mm della proposta Mac è un inviluppo di analisi. Per una posa completa servono anche lo spazio di ripristino degli oggetti attraversati, le proiezioni fisiche delle vie e gli antipad. Restano in vigore le riserve concorrenti e gli accessi U1, POWER, RADIO e USB. In1 e In4 sono piani di riferimento. [Verifica Mac](restore-a.md)

## Ipotesi prioritaria e ostacoli distinti

| Rete | Pad sorgente e XY (mm) | Pad connettore e XY (mm) |
| --- | --- | --- |
| EXP_UART_TX | U1.Y26 (49,000; 23,000) | J3.25 (68,500; 1,145) |
| EXP_UART_RX | U1.Y25 (48,500; 23,000) | J3.26 (68,500; 3,855) |

La sospensione di STORAGE rimuove il conflitto di scrittura osservato da MAC-UART-RESTORE-A. L'inventario sullo stesso padre conferma però l'esito geometrico del lotto STORAGE `7bef5571`. EMMC_CMD, SOC_EMMC_CLK ed EMMC_CLK hanno **zero piste e zero vie dedicate**. R8004 è già isolata e spostarla lascerebbe fissi U1.M25/M26. R8002 porta anche il raccordo VCCQ B.Cu `0f9d3008-ffab-467d-ab0f-aa63608b6c6f` da (47,010; 2,300) a (46,200; 2,700) mm. Il raccordo esce dalla fascia di analisi e richiederebbe una finestra di ripristino sul gruppo VCCQ. L'ipotesi di liberare rame CMD/CLK non produce un insieme di oggetti instradati da interrompere. [Pad, UUID, reti e oggetti](replay-server.json)

La ricerca nativa usa passo 25 µm, cammino fino a 6 mm, rame F.Cu, proiezioni degli ostacoli sui sei strati e PTH da 0,45/0,20 mm. Con pista da 0,20 mm ottiene zero siti su tutti e quattro i pad. La portata radiale su U1 è 0,445 mm per TX e 0,410 mm per RX. Su J3 il cammino resta dentro l'area iniziale del pad nel modello. Con 0,0762 mm, usati per diagnosi, Y25/Y26 restituiscono lo stesso elenco dei primi 16 centri. Già il primo, (50,650; 23,400) mm, più 0,425 mm di proiezione, supera x51,0 e y23,6. I centri più lontani superano anch'essi x51,0 con la proiezione. J3.25/J3.26 conservano zero siti. La ricerca usa l'inviluppo rettangolare della scheda e il limite di 16 risultati per lancio. La selezione diagnostica lascia aperte la coesistenza della coppia, la verifica dei ritorni e la DFM. [Screening](screen-server.json)

La verifica successiva identifica ostacoli distinti dai componenti CMD/CLK. Le distanze sono nominali e con segno. Un valore negativo indica sovrapposizione.

| Pad e centro ipotetico in mm | Ostacolo | Corona–rame / foro–rame | Causa del blocco |
| --- | --- | --- | --- |
| U1.Y25 (50,650; 23,425) | GND F.Cu `3217745d-1d41-4f42-96e6-11d27c9c3bda` | +194,221 / +319,221 µm | Corona a 5,779 µm sotto 0,20 mm. Tratto GND fino a y24,300 e proiezione oltre la finestra. Manca una finestra di ripristino del ritorno. |
| J3.25 (68,500; 0,495) | EXP_SPI_CS0_N In3 `06a85105-9cbd-45e2-8cbf-e2271d13fee2` | −20 / +105 µm | Il centro è già oltre y0,5. Il tratto da x62,000 a x69,225 esce dalla finestra J3 e ha una continuità SPI da ripristinare. |
| J3.26 (68,500; 3,205) | +5V_ADDON In3 `e9ab9573-d5a0-40cc-8a95-7e25b2cd26e3` | −630 / −505 µm | Foro nel ramo di potenza da 1 mm. Gli estremi x65,350 e x70,750 ricadono oltre la finestra J3 e il ramo è sotto riserva POWER. |

Il tratto GND F.Cu `563a1c9f-4bd7-4a81-9f6b-bd4602c4a1ba` del rilievo Mac è diverso dal GND della prima riga. L'accesso alternativo comporta una verifica separata del ramo esplicito, della proiezione sui piani e delle connessioni ripristinate. Gli altri impedimenti Mac includono GND B.Cu e +3V58_WIFI In3 in attraversamento di confine. [Inventario e margini](replay-server.json)

Nessuna delle tre alternative dispone dell'intera finestra di posa e ripristino. Zero UUID rimossi o riposati, zero ore di posa CAD e zero connessioni interrotte o ripristinate. Le ore di analisi attiva non sono state rilevate. Il confronto A/B di rimozione è bloccato alla verifica del perimetro. Il replay di controllo confronta il padre e il padre ricaricato, con controllo separato sul combinato USB.

## Gruppi del padre

| Gruppo | Aperture | Esito |
| --- | ---: | --- |
| Display LCD | 0 | Verificato in continuità sul padre. Conservati RESET e MOSI dei batch precedenti. Timing e ritorno elettrico restano da qualificare. |
| UART TX/RX | 2 | Bloccati i quattro accessi, come sopra. Serve una coppia di lanci separati e un percorso fino a J3 con ritorno verificabile. |
| Espansione SPI, GPIO e USB add-on | 6 | MISO/CS1 e GPIO2/3 richiedono l'escape U1 fuori delega UART. DP/DM richiedono accesso congiunto a U1, geometria differenziale e riferimento. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e il ramo RESET_N lato SoC richiedono accessi U1 fuori delega. L'altro ramo RESET_N termina nel dominio U4/POWER. |
| I²C lento | 4 | Due aperture lato U1 fuori perimetro. U10.B1/A3 danno zero siti PTH nominali nel nuovo screening nativo. Le dorsali precedenti con U10 fisso davano 0/6 e i due rami passivi convergevano sullo stesso accesso In2. |
| Quarzo | 6 | Due aperture lato U1 riservate. Quattro locali bloccate dal budget di carico e dalla disponibilità di una posa compatta con margine di avvio. |
| GND | 10 | Sette aperture coinvolgono U1, tre U8001. Il replay conserva le zone del padre e il DRC non segnala isole di ritorno aperte sul lato periferiche. |
| Interfacce di altre sezioni | 9 | +3V3_IO, PMIC_SLEEP, PMIC_INT_N e THERMAL_SHUTDOWN sono lato POWER/U1. CHASSIS appartiene a J2/Ethernet. |

[Inventario DRC per rete con UUID e XY](../inventario.json) · [Dorsali e ritorni I²C](../dorsale/README.md)

## Replay e saldo

KiCad 10.0.7 rigenera il padre byte per byte dopo refill. Il reload conserva sette record di zona e tutti i 899 gruppi fisici di pad. Le 121 firme DRC, confrontate per tipo, severità, UUID e XY, e i 189 conteggi di rete coincidono fra padre, refill e combinato USB. Il combinato separato ricaricato verifica 921 coppie pregresse e quattro coppie USB. Il combinato contiene il delta del selettore già documentato. Non è emerso un delta PERIPHERALS combinabile. [Risultati riproducibili](replay-server.json)

Dalla radice del feature, con KiCad CLI/pcbnew 10.0.7 e jq:

```bash
r=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/uart
bash "$r/replay-server.sh" "$(mktemp -d)"
```

Per un ambiente isolato, `KICAD_CLI` e `KICAD_PYTHON` possono indicare i wrapper che montano la directory di output. `CAD_REPLAY_ROOT` indica il percorso della directory visto da KiCad. I PCB privati sono rigenerabili dal padre archiviato. Saldo adottato 287/189, con PCB, lock e registro conservati.

SECTION-MEMORY è già sospesa nel registro a `899f8cff`. La sua consegna separata `eda94c19` riporta F3 isolato a 286 aperture e combinato F3+U3 a 285. Il margine specifico foro–G3 di F3 è 15,389 µm sopra 250 µm. Il combinato e la revisione CAM rimangono nel rispettivo lotto, con zero chiusure adottate. Questa sessione ha verificato la distinzione nei documenti della consegna.
