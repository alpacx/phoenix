# EMMC_CMD fra U8001.M5 e R8002.2

**125 aperture su 115 reti.** Un solo accorpamento. Il pull-up è collegato alla memoria. Rimane il tratto di EMMC_CMD verso U1.M26. Il clock EMMC_CLK rimane aperto.

PCB `f1446d063630c8090c854e1a064dc55d9f3dca21a184f21d808c8915a5e11b73`. Padre sw4-termico in `fd964e9b2f6cb76be0b26b7df452ea3670b3ea2b`, confrontati i 20 file del registro. PCB di partenza `6b589501d0b1224073ce09e2a61de4c38e1c98f4263accf062690e8fbc7cfdc7`, manifesto `layout-auto-126-6b589501.json` con SHA-256 `6ed09450ac291fa373e3995cf2dba3f2a21d1b6646ad64c7b5d14e3dc54ace26`.

Dalla radice del worktree, con TMPDIR impostata, eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cmd-portico.sh

Il replay recupera dal registro il padre e le dipendenze storiche. Applica 27 azioni in µm su copia, riempie le zone, ricarica PCB e selettore in KiCad 10.0.7+dfsg-1. Confronta per byte PCB, regole, progetto, tabella delle librerie, manifesto e risultati numerici. Il confronto del DRC usa le firme degli oggetti.

## Comando, alimentazione e segnali vicini

R8002 passa da B a F con centro a 37,900 · 6,530 mm e angolo 180°. La pista da 200 µm esce su B dal centro di M5, raggiunge la via 36eb6c73 a 36,919 · 7,220 mm e su F termina al centro di R8002.2. I due tratti misurano 0,499461 e 0,835429 mm. Totale 1,334889 mm senza il foro. La via da 450/200 µm ha due anelli funzionali. Verificata la continuità con erosione da 99 µm.

R8002.1 raggiunge il nodo originale a 43,700 · 4,200 mm con 6,474774 mm di pista da 200 µm. Il ramo ha una via propria 9650f773 da 450/200 µm a 43,980 · 4,200 mm. Il raccordo su B da 280 µm è ridondante a livello topologico per sovrapposizione dell'anello al terminale. Le prove di interruzione confermano la stessa alimentazione anche con la via di M4 rimossa.

- 37e6fb0f passa a 36,278 · 7,082 mm con anelli su B, In2 e In3. Conservati 350 µm su In2 e 200 µm su In3 e B, con controlli a raggi di 174 e 99 µm.
- La via afb4c3cc di K5 passa a 36,250 · 8,000 mm con contatti B e In3. Percorso su In3 di 10,882486 mm. Il ritorno GND di K8 mantiene 300 µm su B verso da15b030 a 38,256 · 8,330 mm.
- +3V3_IO conserva la sezione di 500 µm su In2 e accorcia il ramo di 75,203 µm. LCD_BL_PWM mantiene 200 µm su F.

| Lunghezze geometriche di rete, esclusi i fori | Padre → candidato in mm |
|---|---:|
| EMMC_IO_1V8 | 56,329870 → 57,226222 |
| EMMC_RESET_N | 11,212833 → 11,795904 |
| +3V3_IO | 298,661723 → 298,586520 |
| LCD_BL_PWM | 16,564971 → 16,819543 |
| GND | 666,258250 → 666,395141 |

## Continuità, DRC e interruzioni

- Verificati 2.008 pad, 411 → 410 gruppi, le 1.084 coppie precedenti e la nuova. In tutto 2.661 controlli. La copia USB conserva quattro coppie, 125 aperture, distribuzione per rete e 121 firme.
- `drc-delta.json` confronta 121 firme via_dangling identiche per tipo, gravità, UUID e posizione. Nessuna violazione aggiunta o rimossa. Fra gli oggetti aperti si hanno 26 rimozioni e 25 aggiunte. Scende solo EMMC_CMD da due a un'apertura. La corrispondenza delle isole distingue un diverso estremo del marcatore da una nuova interruzione.
- `tagli.json` riporta 16 prove e 3 confronti del PHY, 478 confronti di interruzione contro il padre, compresi i 444 pregressi, i quattro miglioramenti di sw4-termico, le sue tre interruzioni e il doppio distacco di GND. Controllati anche i tagli dei rami sostitutivi e delle diramazioni. Ogni ripristino ricontrolla isole e UUID.
- Interrompendo separatamente il lancio da M5, la via e il tratto verso il pull-up si ricostituiscono sempre i 411 gruppi del padre. Verificate le sezioni sul rame ricaricato, 683 prove con 658 ereditate. Confermati i vincoli pregressi delle reti, incluse le sezioni di SW4 e RESET_N.

## Ritorni

Le 334 vie GND comuni ai piani rimangono tali. Delle 605 transizioni precedenti esterne a GND una si allontana dal GND comune più vicino. La via 37e6fb0f di EMMC_IO_1V8 passa da 1,044031 → 1,558303 mm. La via di K5 passa da 1,062132 a 1,044031 mm. La via di CMD dista 1,129584 mm dallo stesso GND 1c2c4697. La nuova via di alimentazione dista 0,769675 mm da 33af8346. Le misure sono distanze fra centri.

Sui piani riempiti In1 perde 0,767799 e guadagna 0,328532 mm². In4 perde 0,767799 e guadagna 0,328532 mm². Controllati rispettivamente 9 e 10 oggetti incrociati. Confrontate tutte le 1306 proiezioni sulla scheda e sul selettore, comprese le 1267 precedenti. Nessuna nuova area fuori copertura oltre gli antipad locali della stessa rete. Conservate le otto finestre pregresse in `margini.json`.

## Margini geometrici residui

Minimi nominali in µm oltre la soglia applicabile, calcolati sui 37 tratti, 5 vie e 2 pad considerati dopo il ricaricamento.

| Misura | Residuo µm |
|---|---:|
| Pista verso rame / foro | 3,999796 / 76,862557 |
| Pad verso rame / foro | 184,805932 / 271,564918 |
| Anello verso rame estraneo | 3,999809 |
| Foro verso rame, confermato da Excellon | 0,499396 |
| Foro verso land / foro | 8,178631 / 205,686663 |
| Anello oltre 100 µm | 25,000000 |
| Courtyard | 1600,000000 |
| Via di bordo GPIO2 ereditata | 0,180000 |

La distanza dalla riserva U2 G9 è 371,536617 µm calcolata sul rame dei segmenti completi, compreso l'obliquo preesistente 340d82ff. T9 dista 2545,084972 µm, H8105 34630,287371 µm e AON ovest 27782,927068 µm.

Per il solo studio di M6 è stata misurata sui Gerber ed Excellon una possibile uscita B da 200 µm con via da 450/200 µm a 37,998 · 7,250 mm verso In2. Residuo minimo di 2,352284 µm rispetto a CMD. La finestra è un calcolo sul rame attuale. Il futuro antipad e la continuità verso R8004.2 restano da verificare su un layout con il clock.

Candidato per integrazione del layout. Restano 125 aperture e 121 segnalazioni di via. Richiedono qualifica i margini inferiori al micron, il ritorno condiviso di M4 e CMD, la posizione su F del pull-up e i vincoli pregressi, incluso il contatto SW4 di 46,44 µm. Mancano misure di timing, SI/PI, EMI e producibilità.
