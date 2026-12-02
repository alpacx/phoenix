# Phoenix RK3562 — backlog hardware per lavori paralleli

## Registro condiviso delle prese in carico

**Prima di avviare l’esecutore, il supervisore deve aver acquisito i lock e scritto “In lavorazione” nella tabella qui sotto.** Il registro operativo è questo file nel worktree del branch `hardware`, individuabile con `git worktree list`. Tutti i supervisori aggiornano la stessa copia, anche quando l’esecutore lavora su un feature branch. Le modifiche locali sono visibili ai worktree dello stesso repository tramite quel percorso. Cloni separati richiedono un registro e un servizio di prenotazione condivisi prima di lavorare in parallelo.

| ID | Stato del lotto | Obiettivo del lotto | Responsabile / sessione | Feature branch | Commit base / checkpoint padre | Ultimo aggiornamento / consegna |
|---|---|---|---|---|---|---|
| ETH | Da correggere | RGMII, MDIO e reset residui | Codex / Sol 6.2 | feature/eth-phy-routing | 8bffb20 / peripheral-rxd0-emmc-vccq | [PHY_CFG_EXT integrato](experiments/phy-power-parallel/layout-eth-cfg-ext.json). 1 collegamento chiuso. [Verifica terminazioni](https://github.com/alpacx/phoenix/tree/feature/eth-phy-routing/hardware/phoenix-g1/migration-rk3562/review/eth-local-terminations): nessuna posa libera dal rame. [Riassetto RXDV/RSET](https://github.com/alpacx/phoenix/commit/ab8bb89) senza chiusure.  [Esperimento PHY_SW e verifiche](https://github.com/alpacx/phoenix/commit/92261d90eb64f61047ca0596c6b8a6398a4c95de). |
| MEM-BYTE-LANE-REVIEW | Pronto per integrazione | Piano fanout byte lane LPDDR4 | Codex | feature/mem-byte-lane-review | a4f1d4c / eth-cfg-ext | [Report](https://github.com/alpacx/phoenix/blob/5484bba7b00c4a2d7899b8645cd404cf044d5805/hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review/MEM-BYTE-LANE-REVIEW.md). SHA PCB dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0. 0 collegamenti chiusi. Prenotazione mantenuta.  [Parziale ripiazzamento](https://github.com/alpacx/phoenix/commit/aee5545dbe6629ad68947b45784973e978f087d9).  [Ripiazzamento completato](https://github.com/alpacx/phoenix/commit/277b1c4dc60866a9dda4acded09261e14b67090a).  [Lanci DQS](https://github.com/alpacx/phoenix/commit/887af599feadf420be069492e5261cdc5d320148) verificati, nessuna geometria locale completa.  [Deviazione DQS](https://github.com/alpacx/phoenix/commit/6bfb252d6c9698f7eac8930c91898668789b100f) preserva 1,1 V e GND nel modello, restano cinque vie segnale interferenti.  [Ricollocazione vie](https://github.com/alpacx/phoenix/commit/3fd2f33f11fb5451fa229d6b33fe212081ce1754) senza configurazione valida a deviazione DQS fissa.  [Varchi In2/In3](https://github.com/alpacx/phoenix/commit/bcb5afb97925b128f198b76afef5dd38179f342e) senza percorso con fanout fisso.  [Riordino DQ5/DQ6/DQS](https://github.com/alpacx/phoenix/commit/bd6d933ea2f1364232f07cc64d3e2a318d217dd5) senza varco utile a quattro lanci. |
| MEM | Integrato | Byte lane, clock, comandi e 1,1 V sul lato U2 | Codex / Sol 6.2 | feature/mem-u2-bundle | 542b4e0 / batch13 | Candidato locale 1,1 V verificato. 3 tratti allargati, 0 collegamenti chiusi. Segnali e alimentazioni aperte residui nel report. [Candidato CAD](experiments/phy-power-parallel/layout-mem-u2-local-width.json) integrato come esperimento sul batch13. |
| PWR | Integrato | Distribuzione e rail locali U4/PMIC | Codex / Sol 6.2 | feature/power-pmic-bundle | 727adec / batch13 | 1 collegamento chiuso C415–U4.48. [Verifiche](experiments/phy-power-parallel/runs/batch13-pwr-local). Checkpoint padre, 294 collegamenti aperti. |
| PWR | Pronto per integrazione | VREF, VDC e feedback PMIC locali | Codex / Sol 6.2 | feature/pwr-feedback | 73bff91 / eth-cfg-ext | 1 chiusura CAD PMIC_1V8A, 288 aperture sul candidato. [Variante rivista](https://github.com/alpacx/phoenix/blob/feature/pwr-feedback/hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-pwr-1v8a-contact.json), contatto U4.44 a 0,002761 mm² e ramo comune +3V3_SYS a 6,734 quadrati. DFM/CAM e prova sotto carico aperte. Tre coupon VREF scartati al DRC. Verifica VDC interna senza siti validi. [DDR_FB e SW3](https://github.com/alpacx/phoenix/commit/8f25b9ee121f928b31b97716d82771e7705c5434) respinti al DRC. Prenotazione mantenuta.  [SW1/SW2 e PMU](https://github.com/alpacx/phoenix/commit/dc9004dfb464d7ae073d44f9daa42dbc67ef4825): verifiche senza nuove chiusure adottabili. |
| FLASH | Da correggere | eMMC: fanout CMD/CLK, VDDI e ritorni locali | Codex / Sol 6.2 | feature/storage-radio-io | 8bffb20 / peripheral-rxd0-emmc-vccq | CMD contende RESET, C6 contende E7 GND. 0 chiusure adottate. [Verifiche](https://github.com/alpacx/phoenix/tree/feature/storage-radio-io/hardware/phoenix-g1/migration-rk3562/review/eMMC-after-vccq).  [Corridoio nord](https://github.com/alpacx/phoenix/commit/13232d7fd50ab6eab031a55c65882d58424aabb8) senza percorso congiunto. |
| USB | Da correggere | Uscite USB2 con riassetto congiunto del connettore | Codex / Sol 6.2 | feature/usb-connector-bundle | 73bff91 / eth-cfg-ext | 0 chiusure dopo riassetto U9 e routing CC2 in entrambi gli ordini. VBUS detect già continuo lato periferico, apertura residua U1.1P14. [Verifica lancio U1](https://github.com/alpacx/phoenix/commit/6302a58bac4cddbcb3ec343a33ed5bf89be7ceef) senza percorso conforme. Variante CAD con tre tratti VBUS migliorati, 917+4 e 121 firme. Prenotazione mantenuta. |
| WIFI | Da correggere | SDIO e clock Wi-Fi | Codex / Sol 6.2 | feature/storage-radio-io | 73bff91 / eth-cfg-ext | Posizioni pull-up interferiscono con PHY_RXD1, vie clock senza distanza utile. 0 chiusure. [Verifiche](https://github.com/alpacx/phoenix/tree/feature/storage-radio-io/hardware/phoenix-g1/migration-rk3562/review/wifi-eth-cfg-ext). |
| IO | Da correggere | Bundle storage, radio e I/O | Codex / Sol 6.2 | feature/storage-radio-io | 775aa9f / eth-rxd0-strap | 0 collegamenti chiusi. [Verifiche](review/storage-radio-io-rxd0). Prenotazione mantenuta. |
| GND | Integrato | Classificare 121 via_dangling | Codex / Sol 6.2 | feature/gnd-audit-via | e222d45 / batch13 | 0c2fd0a · [Report](review/gnd-batch13-via-audit.md) · 0 collegamenti chiusi |
| STACK | Integrato | Stack-up e vincoli USB SS, MDI, memoria e RF | Codex / Sol 6.2 | feature/stack-high-speed | bba9966 / batch13 | [Report](review/stack-high-speed.md). DRC ripetuto, 0 collegamenti chiusi. Conferme fabbricante aperte. |
| MECH | Integrato | Ingombri, fissaggi e dissipazione passiva | Codex / Sol 6.2 | feature/mech-envelope | 435ae9d / batch13-pwr-local | [Report](review/mechanical-batch13-pwr-local.md). Interferenze di quota e verifiche 3D residue. 0 collegamenti chiusi. |
| BOM | Integrato | Riconciliazione distinta e componenti critici | Codex / Sol 6.2 | feature/bom-reconciliation | 3f8309e / batch13-pwr-local | [Report e disponibilità](review/bom-batch13-pwr-local.md). Export in attesa di cinque MPN, tre conflitti e DS1. [Patch codici U22/U23/U26 verificata su batch13-pwr-local](https://github.com/alpacx/phoenix/commit/d5e9936eab97b58d67f5de5a676aed50fe87554c). [Scelte candidate per passivi e DS1](https://github.com/alpacx/phoenix/commit/67e0744e5590edaa5d1aa02bae17ff506602cef2). |
| TEST | Integrato | Piano prima accensione e collaudo | Codex / Sol 6.2 | feature/test-bringup-plan | 0c2fd0a / batch13 | 2026-11-30T13:04+01:00 · [Piano](review/bringup-test-plan.md) · 0 collegamenti chiusi |
| IO-LCD-RESET-RETURN | Pronto per integrazione | Verificare geometria e discontinuità di riferimento di LCD_RESET_N sul PCB accettato, in sola lettura | Codex supervisore / Sol 6.2 | feature/io-lcd-reset-return | 9a92220 / eth-cfg-ext | 2026-12-01T15:34+01:00 · [Report e riproduzione](review/io-lcd-reset-return/IO-LCD-RESET-RETURN.md) · SHA-256 padre `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` · Output dell’audit riprodotto byte per byte · Vuoto In4 di 0,850 mm sotto In3, già presente in batch9 · 0 collegamenti netti chiusi. |
| GND-CHASSIS-AUDIT | Pronto per integrazione | Riconciliare in sola lettura le due aperture CHASSIS del RJ45 e documentarne il rapporto con GND | Codex supervisore / Sol 6.2 | feature/gnd-chassis-audit | 51e8af1 / eth-cfg-ext | 2026-12-02T10:31+01:00 · [Report e riproduzione](review/gnd-chassis-audit/GND-CHASSIS-AUDIT.md) · SHA-256 padre `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` · Output riprodotto byte per byte · Due aperture CHASSIS confermate per UUID e XY rispetto a batch13 · 0 collegamenti netti chiusi. |
| GND-CHASSIS-P10 | Pronto per integrazione | Collegare J2.P10 a J2.SHIELD0 su CHASSIS in copia privata o dimostrare un blocco | Codex supervisore / Sol 6.2 | feature/gnd-chassis-p10 | 51e8af1 / eth-cfg-ext | 2026-12-02T11:38+01:00 · [Candidato riproducibile e verifiche](review/gnd-chassis-p10/GND-CHASSIS-P10.md) · SHA-256 padre `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` · 1 chiusura CAD P10–SHIELD0, 289→288, 917+4 coppie e 121 firme DRC conservate · Isolamento ed EMC dell’assieme da qualificare · Zona J2/RJ45 prenotata. |

**Sincronizzazione con GitHub.** Prima di prenotare, verifica lo stato della riga su `origin/hardware`. Pubblica su `origin/hardware` ogni cambio di stato del registro con un push normale. Avvia l’esecutore solo dopo che il push della presa in carico è riuscito. Se Git rifiuta il push perché il remoto è avanzato, rileggi il registro remoto prima di riprovare. Se il lotto o una risorsa necessaria è già prenotata, lascia la precedenza alla presa in carico pubblicata e scegli un altro lotto. I lock locali continuano a proteggere i worktree che condividono la stessa directory Git.

### Chi aggiorna il registro e quando

1. **Presa in carico — supervisore.** Scegli un pacchetto disponibile. Usa come radice dei lock la sottocartella `phoenix-task-locks` del percorso restituito da `git rev-parse --path-format=absolute --git-common-dir`. Acquisisci con `mkdir` atomico il lock `<ID>` e, per il CAD, i lock delle zone condivise. Registra nel lock proprietario, hash PCB padre, obiettivo, XY, strati, componenti e worktree. Un lock esistente rende indisponibile la risorsa anche se la tabella dice «Disponibile». In caso di conflitto libera solo i lock appena acquisiti da te.
2. **Avvio — supervisore.** Prepara il feature branch. Aggiorna la riga con stato **In lavorazione**, obiettivo preciso, identificativo del responsabile, branch, commit di partenza, checkpoint e data/ora con fuso. Rileggi la riga dal worktree `hardware` prima di avviare l’esecutore. Se la registrazione fallisce, sospendi l’avvio.
3. **Sospensione o consegna — supervisore.** In caso di stop scrivi **Sospeso** e il punto di ripresa. A lotto completato scrivi **Pronto per integrazione** e indica il percorso della consegna, le verifiche e i collegamenti netti chiusi. In entrambi i casi conserva la prenotazione.
4. **Esito — integratore.** Dopo verifica e merge su `hardware`, scrivi **Integrato** con il commit e l’esito. Se servono correzioni, scrivi **Da correggere** e mantieni la prenotazione. In caso di scarto definitivo scrivi **Scartato** con il motivo. Dopo aver registrato integrazione o scarto, libera i lock del lotto. Se il pacchetto richiede altro lavoro, aggiungi una nuova riga **Disponibile** per il lotto successivo, conservando la riga precedente.

**Scritture concorrenti.** Per ogni aggiornamento della tabella, anche da parte dell’integratore, acquisisci con `mkdir` il lock breve `phoenix-task-locks/_registro`. Se è occupato, attendi. Dopo averlo acquisito, rileggi il file dal disco, modifica solo la riga interessata, verifica il salvataggio e rilascia il lock breve. Se riga e lock di pacchetto discordano, il supervisore verifica con il proprietario prima di riassegnare. Questa procedura vale anche per i task di sola analisi.

## Base comune

Per nuovi lotti usa il [checkpoint corrente](README.md#checkpoint-corrente) e verifica il suo hash. Le metriche e l’inventario qui sotto documentano il batch13 storico.

Il [checkpoint batch13](experiments/phy-power-parallel/layout-batch13.json) registra **295 collegamenti minimi aperti su 192 reti**. Il [DRC](experiments/phy-power-parallel/runs/batch13/drc.json) identifica i due estremi e le coordinate di ogni collegamento. La [verifica](experiments/phy-power-parallel/runs/batch13/verification.json) e il [README della migrazione](README.md) conservano rispettivamente le prove e le ipotesi già scartate. SHA-256 del PCB di partenza: `c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90`.

## Prima assegnazione

Per partire con tre LLM, assegnare **ETH** a un progettista CAD, **MEM** a un secondo progettista per uno studio di escape su copia privata e **STACK** a un revisore in sola lettura. ETH e MEM possono esplorare sullo stesso checkpoint. Prima di fissare le uscite dal SoC devono concordare con l’integratore pad, strati e spazio per i via. Ripartire dall’ultimo risultato accettato ogni volta che un lotto concorrente occupa quello spazio.

| ID | Primo risultato da consegnare | Dipendenze e conflitti da riservare |
|---|---|---|
| ETH | Rivedere insieme induttore, condensatori PHY, alimentazioni e array resistivi intorno a U5. Produrre un candidato che chiuda un gruppo RGMII o MDIO con lunghezze, ritorni e disaccoppiamento verificati. | Riservare area U5 con PWR. Lato RJ45, chiudere le quattro coppie MDI dopo STACK e coordinare CHASSIS con GND. |
| MEM | Proporre escape congiunto di una byte lane LPDDR4, DQ/DM e DQS±. Estendere poi a clock e comando/indirizzo. Allegare lunghezze e riferimenti per strato. | Area BGA U1 e memoria condivisa con PWR e FLASH. Consultare lo screening DQS già svolto. Riservare alimentazione e ritorni prima della posa. |
| PWR | Partire da un rail con più isole. Dimensionare percorso, colli di bottiglia e via, mantenere i loop di commutazione e feedback corti. Chiudere poi i rail SoC, DDR, SD e analogici. | Coordinare U4, induttori e corridoi con ETH/MEM. Per L402 verificare il piano di riferimento DDR interessato. |
| FLASH | Risolvere insieme CMD/STRB della eMMC e l’uscita M5/M6, poi dati, clock e VDDI. Se si riusa il ramo già studiato, ripristinare C8003.1 e U8001.P3/P5. | Riservare l’uscita BGA con MEM. Coordinare EMMC_IO_1V8 con PWR. |
| USB | Chiudere USB2 e rilevamento VBUS, poi coppie SoC–mux–connettore per entrambi gli orientamenti. Consegnare geometria e percorsi di ritorno. | SS dipende da STACK. Concordare corridoi U1 e protezioni lato connettore. |
| WIFI | Separare i lotti SDIO, oscillatore e RF. Per D0/D3 documentare cosa cambia rispetto ai tentativi respinti. Verificare percorso verso antenna e relativo keepout. | Coordinare U1 con MEM e antenna con MECH. RF dipende dallo stack e dal case. |
| IO | Chiudere espansione, debug, recovery, reset e clock di sistema. Sul display già collegato qualificare timing e ritorno di LCD_RESET su In4. | Riservare U1, connettore di espansione e area quarzo. Coordinare i reset PMIC con PWR. |
| GND | Ricostruire le isole di massa, qualificare le due connessioni CHASSIS e classificare i 121 via_dangling esistenti per oggetto e funzione. | Revisione in parallelo. Modifiche a piani e zone riservate all’integratore dopo confronto con tutti i flussi interessati. |
| STACK | Confrontare costruzioni 7628/3313, geometrie producibili e riferimenti per USB SS, MDI, memoria e RF. Consegnare tabella strato/geometria/tolleranza con fonte e incognite per il fabbricante. | Analisi indipendente. Un cambio dello stack invalida le verifiche di geometria dipendenti. |
| MECH | Verificare interferenze 3D di RJ45, USB-C, antenna, schermo, comando, fissaggi, dissipatore passivo e scheda impilata. Riportare margini e modelli mancanti. | Sola lettura. Qualunque spostamento di fori, contorno o connettori richiede nuova assegnazione delle aree. |
| BOM | Confrontare BOM, footprint, varianti montate e disponibilità JLCPCB. Evidenziare sostituzioni che cambiano package, pinout o caratteristiche elettriche. | Indipendente dal rame. Consegnare elenco delle eccezioni prima del congelamento della distinta. |
| TEST | Preparare piano di prima accensione con punti di misura, sequenza rail, corrente USB-C disponibile, recovery/boot da flash, memoria, Ethernet, USB, radio e temperatura sotto carico. | Piano eseguibile subito. Misure e collaudo richiedono un prototipo. |

## Un feature branch per ogni task

Quando prende in carico un task, anche di sola analisi, l’agente crea da `hardware` aggiornato un branch dedicato nel formato `feature/<id-task>-<descrizione-breve>`, per esempio `feature/eth-rgmii-mdio`. Registra il nome del branch e il commit di partenza accanto all’assegnazione. Tutto il lavoro del task, inclusi i checkpoint intermedi, resta sul suo branch.

Solo a task completato l’integratore verifica la consegna rispetto a `hardware` corrente ed esegue il merge del feature branch su `hardware`. Per i task CAD valgono i controlli sotto. Per i task di analisi occorre un report che soddisfi il criterio di consegna. Un task parziale, sospeso o da correggere rimane sul proprio feature branch.

## Come integrare senza perdere lavoro

1. Il supervisore registra nelle prenotazioni di ciascun lotto ID, agente, hash padre, pad e reti, rettangolo XY in mm, strati e passivi mobili. Una collisione su area, via, piani o componenti richiede coordinamento anche con nomi di rete diversi.
2. Ciascun agente scrive solo nella propria copia del progetto e nella directory di consegna del proprio lotto. Il PCB accettato, regole, librerie, manifest e README condivisi sono di competenza dell’integratore. I lotti di sola verifica consegnano un report. Gli agenti CAD consegnano una modifica riproducibile, hash padre e candidato, oggetti toccati e risultati prima/dopo.
3. L’integratore applica un solo lotto alla volta. Se l’hash padre è superato, riapplica le modifiche alla base corrente oppure restituisce il lotto per revisione. Evitare il merge testuale di due PCB KiCad e la sostituzione del PCB corrente con una copia derivata dal vecchio padre.
4. Ricaricare da disco e verificare continuità dei pad obiettivo, coppie pregresse (911 al batch13), quattro verifiche USB e conteggi globali. Confrontare DRC per tipo, oggetti e posizione, verificare larghezze, ritorni, decoupling e distanze applicabili. Registrare separatamente collegamenti netti chiusi e miglioramenti a conteggio invariato.
5. Pubblicare il nuovo checkpoint con hash e padre solo dopo accettazione. Riesaminare i lotti in corso che intersecano l’area. In caso di rifiuto, mantenere il padre e registrare ostacolo e ipotesi già provata.

## Chiusura dell’intera scheda

- **Integrazione CAD** — Esaurire l’inventario sotto, ripetere ERC, confronto schema/PCB, DRC, analisi delle esclusioni e dei via residui. Verificare integrità dei segnali e dell’alimentazione per i percorsi critici.
- **Preparazione prototipo** — Dopo congelamento di stack, meccanica e BOM, confrontare Gerber, fori, file di posizionamento e disegni di assemblaggio con il PCB accettato. Chiudere i dubbi di fabbricazione con evidenza esplicita.
- **Qualifica fisica** — Applicare TEST al prototipo, includendo avvio a freddo e replug USB, throughput bidirezionale sostenuto, stabilità termica nel case e prestazioni RF con antenna interna/esterna. Le verifiche CAD e le misure sulla ROCK restano evidenze distinte dalle misure sulla Phoenix.

## Inventario dei collegamenti da assegnare

Ogni rete compare una volta. Il numero tra parentesi indica i collegamenti minimi ancora aperti nel DRC del batch13. La responsabilità primaria elencata qui serve a evitare doppi conteggi quando più pacchetti interessano lo stesso componente.

**ETH — 32 reti, 44 collegamenti**

`ETH_MDC` (1), `ETH_MDI0_N` (2), `ETH_MDI0_P` (2), `ETH_MDI1_N` (2), `ETH_MDI1_P` (2), `ETH_MDI2_N` (2), `ETH_MDI2_P` (2), `ETH_MDI3_N` (2), `ETH_MDI3_P` (2), `ETH_MDIO` (2), `ETH_RESET_GPIO_N` (1), `ETH_RXCLK` (1), `ETH_RXD0` (1), `ETH_RXD1` (1), `ETH_RXD2` (1), `ETH_RXD3` (1), `ETH_RXDV_CRS` (1), `ETH_TXD1` (1), `ETH_TXD2` (1), `ETH_TXEN` (1), `PHY_CFG_EXT` (1), `PHY_RSET` (1), `PHY_RXD0` (2), `PHY_RXD2` (2), `PHY_RXD3` (1), `PHY_RXDV_CRS` (2), `PHY_TXCLK` (1), `PHY_TXD0` (1), `PHY_TXD1` (1), `PHY_TXD2` (1), `PHY_TXD3` (1), `PHY_TXEN` (1).

**FLASH — 14 reti, 17 collegamenti**

`EMMC_CLK` (1), `EMMC_CMD` (2), `EMMC_D0` (1), `EMMC_D1` (1), `EMMC_D2` (1), `EMMC_D3` (1), `EMMC_D4` (1), `EMMC_D5` (1), `EMMC_D6` (1), `EMMC_D7` (1), `EMMC_IO_1V8` (3), `EMMC_STRB` (1), `EMMC_VDDI` (1), `SOC_EMMC_CLK` (1).

**GND — 2 reti, 12 collegamenti**

`CHASSIS` (2), `GND` (10).

**IO — 16 reti, 22 collegamenti**

`ADDON_USB_DM` (1), `ADDON_USB_DP` (1), `DEBUG_TX` (1), `EXP_GPIO2` (1), `EXP_GPIO3` (1), `EXP_SPI_CS1_N` (1), `EXP_SPI_MISO` (1), `EXP_UART_RX` (1), `EXP_UART_TX` (1), `I2C0_SCL` (2), `I2C0_SDA` (2), `RECOVERY_ADC` (1), `RESET_N` (2), `XIN24M` (3), `XOUT24M` (1), `XTAL24_DRIVE` (2).

**MEM — 64 reti, 64 collegamenti**

`DDR_RZQ` (1), `LPDDR4_A0_A` (1), `LPDDR4_A0_B` (1), `LPDDR4_A1_B` (1), `LPDDR4_A2_A` (1), `LPDDR4_A2_B` (1), `LPDDR4_A3_A` (1), `LPDDR4_A3_B` (1), `LPDDR4_A4_A` (1), `LPDDR4_A4_B` (1), `LPDDR4_A5_A` (1), `LPDDR4_A5_B` (1), `LPDDR4_CKE0_A` (1), `LPDDR4_CKE0_B` (1), `LPDDR4_CLKN_A` (1), `LPDDR4_CLKN_B` (1), `LPDDR4_CLKP_A` (1), `LPDDR4_CLKP_B` (1), `LPDDR4_CS0N_A` (1), `LPDDR4_CS0N_B` (1), `LPDDR4_DM0_A` (1), `LPDDR4_DM0_B` (1), `LPDDR4_DM1_A` (1), `LPDDR4_DM1_B` (1), `LPDDR4_DQ0_A` (1), `LPDDR4_DQ0_B` (1), `LPDDR4_DQ10_A` (1), `LPDDR4_DQ10_B` (1), `LPDDR4_DQ11_A` (1), `LPDDR4_DQ11_B` (1), `LPDDR4_DQ12_A` (1), `LPDDR4_DQ12_B` (1), `LPDDR4_DQ13_A` (1), `LPDDR4_DQ13_B` (1), `LPDDR4_DQ14_A` (1), `LPDDR4_DQ14_B` (1), `LPDDR4_DQ15_A` (1), `LPDDR4_DQ15_B` (1), `LPDDR4_DQ1_A` (1), `LPDDR4_DQ1_B` (1), `LPDDR4_DQ2_A` (1), `LPDDR4_DQ2_B` (1), `LPDDR4_DQ3_A` (1), `LPDDR4_DQ3_B` (1), `LPDDR4_DQ4_A` (1), `LPDDR4_DQ4_B` (1), `LPDDR4_DQ5_A` (1), `LPDDR4_DQ5_B` (1), `LPDDR4_DQ6_A` (1), `LPDDR4_DQ6_B` (1), `LPDDR4_DQ7_A` (1), `LPDDR4_DQ7_B` (1), `LPDDR4_DQ8_A` (1), `LPDDR4_DQ8_B` (1), `LPDDR4_DQ9_A` (1), `LPDDR4_DQ9_B` (1), `LPDDR4_DQS0N_A` (1), `LPDDR4_DQS0N_B` (1), `LPDDR4_DQS0P_A` (1), `LPDDR4_DQS0P_B` (1), `LPDDR4_DQS1N_A` (1), `LPDDR4_DQS1N_B` (1), `LPDDR4_DQS1P_A` (1), `LPDDR4_DQS1P_B` (1).

**PWR — 31 reti, 86 collegamenti**

`+1V1_LPDDR4` (17), `+1V8_SYS` (6), `+3V3_IO` (3), `+3V3_PMU` (2), `+3V3_SD` (1), `DDR_FB` (2), `PMIC_1V8A` (1), `PMIC_1V8D` (1), `PMIC_INT_N` (1), `PMIC_SLEEP` (2), `PMIC_SW1` (1), `PMIC_SW2` (1), `PMIC_SW3` (1), `PMIC_SW4` (1), `PMIC_VDC` (1), `PMIC_VREF` (1), `THERMAL_SHUTDOWN` (1), `VCCA1V8_IMAGE` (1), `VCCA1V8_PMU` (3), `VCCA_1V8` (6), `VCCIO_SD` (1), `VDDA0V9_IMAGE` (3), `VDDA0V9_PMU` (4), `VDDA_0V9` (6), `VDD_CPU` (5), `VDD_GPU` (4), `VDD_GPU_COM` (1), `VDD_LOGIC` (6), `VDD_LOGIC_COM` (1), `VDD_NPU` (1), `VDD_NPU_COM` (1).

**USB — 21 reti, 32 collegamenti**

`MUX_TX1_N` (1), `MUX_TX1_P` (1), `MUX_TX2_N` (1), `MUX_TX2_P` (1), `SOC_USB_RX_N` (1), `SOC_USB_RX_P` (1), `SOC_USB_TX_N` (1), `SOC_USB_TX_P` (1), `SOC_VBUS_DET` (1), `USB_AVDD_0V9` (1), `USB_AVDD_1V8` (1), `USB_DM` (2), `USB_DP` (3), `USB_RX1_N` (2), `USB_RX1_P` (2), `USB_RX2_N` (2), `USB_RX2_P` (2), `USB_TX1_N` (2), `USB_TX1_P` (2), `USB_TX2_N` (2), `USB_TX2_P` (2).

**WIFI — 12 reti, 18 collegamenti**

`WIFI_ANT` (1), `WIFI_CLK` (1), `WIFI_CMD` (2), `WIFI_D0` (2), `WIFI_D1` (2), `WIFI_D2` (1), `WIFI_D3` (2), `WIFI_REG_ON` (1), `WIFI_RF` (1), `WIFI_XIN` (2), `WIFI_XOUT` (1), `WIFI_XTAL_OUT` (2).
