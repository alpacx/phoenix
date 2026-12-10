# SECTION-PERIPHERALS · Accesso TX da J3.25

**SOSPESO.** Il combinato privato collega J3.25 alla nuova corona TX su B.Cu e conserva l'accesso RX da J3.26. U1.Y26 e U1.Y25 restano separati dai rispettivi pad di J3. **Nuove chiusure su copia 0, adottate 0.** Restano 287 aperture su 189 reti. [PCB del coupon](combinato/phy-joint.kicad_pcb) · [Controlli sul coupon ricaricato](evidenze/coupon-checks.json)

## Presa in carico e perimetro

Il 10 dicembre 2026 la nota ADAPT-801faefd49168c5f riportava «In lavorazione», titolare phoenix-server, branch feature/section-peripherals e ultima consegna `aa3f9304a1d8a0bf55105e839df813eca1b73a7d`, HEAD del feature. Il BACKLOG del worktree operativo e il blob di `origin/hardware@49c4db85e99184cc42e1fa0d5707897ea40a6f5f` coincidevano sullo SHA-256 `3d6689f92275d5575f2a209779bb09e791231df2f498144654079da69118b3bf`. Il PCB C1612/R1503 estratto da `d58ae00d`, da `origin/hardware` e dall'archivio usato nel replay ha l'hash del padre in tabella.

I due lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS concordavano su phoenix-server, subentro UART e IO locale a `8e9818248818`. Il lock IO conservava codex-root e l'esclusione U1/PHY. Gli altri sei lock di sezione erano assegnati al server e le sei righe sospese. Le due lavorazioni registrate a U2.G9 e U2.T9 sono rispettivamente in x31,75–34,60 e x29,10–32,75 mm. Le riserve di stampa e accoppiamento J3 riguardano il connettore fisso. Al controllo precedente al taglio il namespace visibile era privo di editor CAD o scrittori sui PCB di ingresso. La directory delle prove era privata e nuova, con KiCad CLI/pcbnew 10.0.7 ARM64, 2 CPU, circa 9 GiB di RAM disponibili e 3,2 GiB liberi su disco.

La finestra della nota è x67,40–69,55 e y0,05–2,35 mm. Lo storico aveva provato la sola riposa GPIO0 e l'omissione di singoli oggetti per TX. Qui cambiano insieme CS0 e clock su In3 e la PTH SDA fra F.Cu e B.Cu. I tratti nuovi sono larghi 0,200 mm. Il confronto poligonale per rete e strato verifica la sagoma del rame fuori finestra, comprese le code dei lunghi segmenti SPI che vengono suddivisi. Le proiezioni nominali delle transizioni, di raggio 0,425 mm, sono interamente nella finestra. Footprint, fori meccanici, contorno, definizioni delle zone e regole sono verificati sui record serializzati. In1 e In4 ricevono soltanto il refill.

Il delta elenca i 16 UUID sorgente e i vertici. Prima di ogni modifica salva SHA d'ingresso, pad, reti, UUID, XY, strati, larghezze e forature. La PTH SDA `00edbe7f-65b6-4148-9c17-0270f35313bc` passa da (68,075; 1,795) a (67,855; 1,905) mm. TX usa J3.25 `edf8615c-85a1-40f7-81ff-e2e0cb37a179` a (68,500; 1,145) mm e 0,650 mm di pista frontale fino alla PTH a (68,500; 0,495) mm. [Delta con waypoint e UUID](route.py) · [Prima del taglio](evidenze/gap-before.json) · [Prima della riposa](evidenze/pose-before.json) · [Prima di TX](evidenze/coupon-before.json) · [Prima dell'inverso](evidenze/undo-before.json)

## Taglio, ripristino e DRC nativo

| Stadio dopo refill e reload | SHA-256 PCB | Partizioni | Aperture / reti | Firme DRC |
|---|---|---:|---:|---:|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` | 899 | 287 / 189 | 121 |
| Combinato d'ingresso con RX e selettore USB | `9df59010c07710e1edaa010703f714514bcfa7fc31534a3d3a535f416608433c` | 900 | 287 / 189 | 122 |
| Taglio locale CS0, clock, SDA | `dbef499db899e0d687ad47da4c011515a8ae9ac66057f834df3b2ebd65f1b60e` | 903 | 290 / 192 | 127 |
| A · sola riposa | `74b1c8f13d5109771830322985bc4e352658d2bc9c1af4cf93d9568a6d6daecc` | 900 | 287 / 189 | 122 |
| B · A con lancio TX | `99003bda77961bf65fba89d81cec87483e47ac56b3dac0d581a11792369f2976` | 900 | 287 / 189 | 123 |
| Inverso da B | `9df59010c07710e1edaa010703f714514bcfa7fc31534a3d3a535f416608433c` | 900 | 287 / 189 | 122 |

Il taglio isola J3.34 da U1.AG17 e R2103.1, J3.31 da U1.AE16 e J3.23 da U1.AE15 e R2101.1. Si perdono temporaneamente tre unioni topologiche, pari a cinque relazioni tra pad. A le ripristina tutte. Al taglio passano 918 delle 921 coppie storiche e i quattro controlli USB. Il controllo completo delle partizioni rileva anche il clock. Su A, B e inverso passano tutte le 921 coppie e i quattro controlli USB. Il comparatore USB è ricostruito dal padre indipendentemente dal coupon. [Taglio](evidenze/gap-checks.json) · [Ripristino](evidenze/pose-checks.json) · [Inverso](evidenze/undo-checks.json)

La posa A supera la verifica delle 122 firme per tipo, severità, UUID e XY prima di creare B. La sola firma aggiunta da B è `via_dangling` sulla PTH TX `b3b134cd-5139-5262-bffb-c7f8df1359b6`. La precedente firma RX resta alla PTH di J3.26. Il confronto per rete e per partizione esclude una chiusura compensata da una perdita altrove.

## Fabbricazione e ritorni

| Minimo nominale da Gerber | Misura, µm | Margine, µm |
|---|---:|---:|
| Corona TX – CS0 su In3 | 235,000 | +35,000 su 200 |
| Corona SDA – clock su In3 | 216,335 | +16,335 su 200 |
| CS0 – clock su In3 nel raccordo e ai giunti | 200,000 | 0 su 200 |
| Corona TX – asse del profilo Edge.Cuts | 270,000 | +20,000 su 250 |
| Foro TX – land estraneo, minimo dei sei strati, J3.23 su F.Cu | 328,515 | +78,515 su 250 |
| Foro SDA – land estraneo, minimo dei sei strati, J3.21 su F.Cu | 331,856 | +81,856 su 250 |

Le due PTH misurano Ø0,450/0,200 mm sui sei strati. L'Excellon conferma il solo spostamento SDA e il colpo aggiuntivo TX. L'anello nominale è 125 µm, ridotto a 100 µm nell'ipotesi di un disassamento radiale di 25 µm. Il distacco minimo corona–piano è 200,500 µm per entrambe. Il tratto SPI a 200 µm ha esaurito il margine geometrico sulla regola. Restano da qualificare incisione, registrazione, foratura e tolleranza del profilo. [Misure per strato e oggetto](evidenze/cam-tx.json) · [Gerber e Excellon di ingresso, A e B](evidenze/cam-tx.zip)

**A → B.** Entrambi i piani hanno XOR di 489.690,692 µm², interamente nella finestra. La perdita aggiuntiva sotto le 8.199 piste di A è **0 µm²**. Sulla pista TX il vuoto terminale occupa 100.299,500 µm² e arriva a 429,172 µm dal centro del foro. I rami SDA su F.Cu/B.Cu e TX su F.Cu hanno 0 µm² scoperti fuori dal proprio antipad terminale. La misura controlla l'intera larghezza e usa lo stadio senza il foro come controprova. Le piste SPI riposate conservano il riferimento In4.

**Ingresso → A.** Il refill per spostare SDA genera su ciascun piano un XOR di 423.071,397 µm², di cui 0,045294 µm² fuori finestra. Il confronto poligonale rileva 0 µm² di perdita sotto le piste fisse riferite a In1 e residui da 0,026628 a 0,048005 µm² sotto tredici segmenti fissi +5V_ADDON riferiti a In4. I segmenti si sovrappongono ai giunti. Il rapporto riporta ogni UUID, senza sommare le aree sovrapposte. Lo zero rigoroso sotto le piste fisse vale per il lancio TX rispetto ad A. Il confronto fra ingresso e A conserva il residuo numerico misurato. [Differenziale dei piani per la riposa](evidenze/pose-checks.json) · [Differenziale dei piani per il lancio](evidenze/coupon-checks.json)

I quattro pad GPIO0 e i dieci pad +5V_ADDON restano collegati. L'area GPIO0 su In2 senza riferimento In1 scende da 431.152,665 a 428.587,866 µm². L'area senza riferimento sotto il lancio RX rimane 100.299,500 µm² lungo tutta la prova. [Verifiche pregresse sul combinato](evidenze/inherited.json)

## Classificazione della sezione

Il replay riconcilia 476 partizioni di pad sulle 189 reti aperte del padre con le 287 aperture del DRC. L'inventario di sezione comprende 41 aperture, incluse nove d'interfaccia. [Partizioni del padre rigenerate e confrontate](../gpio0-rx/parent-groups.json) · [Marker di sezione con UUID e XY](../inventario.json)

| Gruppo | Aperture del padre | Esito e causa |
|---|---:|---|
| Display | 0 | Continuità verificata, inclusi LCD_RESET e MOSI. Timing aperto. |
| UART espansione | 2 | Accessi TX e RX verificati sul retro di J3. A U1.Y25 l'area PTH raggiungibile resta zero persino omettendo tutto il rame instradato. A U1.Y26 è zero anche liberando il rame UART. I vincoli residui includono WIFI_HOST_WAKE e il tratto +3V58_WIFI da (49,700; 24,900) a (49,700; 19,900), che oltrepassa la finestra SoC. |
| Altra espansione | 6 | EXP_GPIO2/3 e SPI MISO/CS1 richiedono l'uscita U1.K3/L2/AE18/AF15. ADDON_USB_DP/DM richiedono le due uscite U1.AE27/AE26 e un percorso differenziale riferito. Oltre il perimetro J3. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e RESET_N raggiungono U1.AE20, U1.D26 e U1.1P12. Il secondo ramo RESET_N arriva a U4.67/POWER. |
| I²C lento | 4 | Due aperture lato U1. Sui due lati U10.B1/A3 l'area PTH utile resta zero anche liberando il rame del bus. GND, WIFI_VBAT, WIFI_REG_ON e +3V3_PMU limitano il corridoio. I sei percorsi già provati a U10 fisso risultano bloccati, e gli accessi dai passivi convergono su (70,000; 27,725) mm. |
| Quarzo | 6 | Due aperture lato U1 e quattro locali. Le pose compatte esaminate superano il budget di 12 pF anche a 0 pF/pin, con 13,05/12,40 pF stimati sugli stack 3313/7628. Margine di avvio da verificare. |
| Ritorni GND | 10 | Sette aperture coinvolgono U1 e tre U8001. Le sfere interessate sono fuori dalla finestra di ripristino J3. |
| Interfacce adiacenti | 9 | +3V3_IO (3), PMIC_SLEEP (2), PMIC_INT_N e THERMAL_SHUTDOWN richiedono POWER o l'uscita U1. CHASSIS (2) interessa J2/Ethernet e l'isolamento. |

È stata verificata anche l'ipotesi di lasciare SDA al centro originale e riposare solo le due piste SPI su In3. Fra i centri di esclusione di TX e SDA rimangono **317,708 µm** per intersecare il taglio da bordo a bordo della finestra. Servono almeno 400 µm tra gli assi delle due piste. Le esclusioni chiudono il passaggio rispettivamente al bordo inferiore e superiore. Per la prosecuzione da U1 e U10 lo screening usa le finestre pregresse, larghezza 0,200 mm, proiezione PTH di raggio 0,425 mm e rilassamento geometrico di 1 µm. Sul coupon ritrova il sito TX effettivo come controllo positivo. Il rapporto distingue i soli pad, i pad con vie estranee, il rame estraneo completo e la scheda effettiva. Elenca UUID e XY degli ostacoli che riducono la regione dei centri. [Prove distinte e finestre di ripristino](evidenze/escape.json) · [Percorsi I²C precedenti](../dorsale/README.md)

SECTION-MEMORY è sospesa alla consegna `b01aa057`. Il suo risultato storico separato su F3 senza via U3 è 286 aperture, foro–U2.G3 di 265,389 µm e margine di 15,389 µm su 250. Il suo combinato con U3 resta a 285 aperture e la revisione CAM rimane presso MEMORY.

## Riproduzione

Dalla radice del feature con KiCad CLI e pcbnew 10.0.7, Python 3 e Git, eseguire il replay in una directory vuota. Il kit recupera i blob storici dal repository. In un runtime isolato, `KICAD_CLI` e `KICAD_PYTHON` designano i wrapper locali e `CAD_REPLAY_ROOT` il percorso del replay visibile al runtime.

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/tx-spi-sda
bash "$kit/replay.sh" "$(mktemp -d)"
```

Il replay confronta il PCB, il rollback, le preimmagini, i controlli di stadio, lo screening e 24 file CAM. Per il confronto byte per byte vengono normalizzate le date di esportazione.

Il replay finale del 10 dicembre 2026 in directory vuota è terminato con esito positivo dalle 19:33:46 alle 19:35:06 UTC, **80 s (0,0222 h)**. Ha riprodotto byte per byte il PCB combinato, il rollback, le preimmagini, i rapporti e l'archivio CAM, SHA-256 `22db24eda6c253cbe298b1db6d9e99c8f72551a387253b4f149bfcb8a45b48e1`. Dal primo DRC alle 19:25:29 al termine del replay sono trascorsi **577 s (0,1603 h)**, incluse preparazione, analisi e verifiche intermedie sul server.
