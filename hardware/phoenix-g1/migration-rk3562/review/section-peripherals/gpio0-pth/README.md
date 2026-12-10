# SECTION-PERIPHERALS · Via EXP_GPIO0 a centro fisso

**SOSPESO.** La PTH Ø0,500/0,200 mm recupera il riferimento In1 sotto EXP_GPIO0. Il combinato mantiene il lancio da J3.26 alla corona RX su B.Cu. U1.Y25 è ancora isolato. Nuove chiusure topologiche su copia **0**, adottate **0**. Il padre e il combinato hanno 287 aperture sulle stesse 189 reti. [PCB del combinato](combinato/phy-joint.kicad_pcb) · [Confronti dopo refill e reload](verification.json)

## Presa in carico e preimmagini

Il 10 dicembre 2026 la riga operativa ADAPT-3132a5982dcac790 riportava «In lavorazione», titolare phoenix-server, feature/section-peripherals e ultima consegna `89c72d73f955d1bea4dba2569c8a0bdcbd1a8cd1`, HEAD del feature. Il BACKLOG operativo e il blob su `origin/hardware@087319c7b332823872855ad33137e48c2b388570` coincidevano sullo SHA-256 `97992f7e436fbb243d877c2f0dccd3745af53b3d446a75a5470e7fd433fb7547`. Il PCB C1612/R1503 estratto dall'antenato `d58ae00d`, dal riferimento pubblicato e dal kit del replay ha lo stesso hash riportato sotto.

I lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS concordavano su phoenix-server, subentro UART e IO locale a `8e9818248818`. La coda indicava questo feature. Gli altri sei lock di sezione erano assegnati al server e le sei sezioni sospese. Nel namespace visibile non risultavano editor o altri worker CAD. I worktree storici IO e zona-U1-escape indicati dai lock erano assenti. I lotti attivi U2.G9 e U2.T9 erano separati dalla finestra e dalle proiezioni fisiche. Il lavoro ha usato una directory privata nuova, KiCad 10.0.7 ARM64, 2 CPU, 9,3 GiB di RAM disponibili e 3,3 GiB di disco libero alla presa in carico.

Prima di ciascun delta, diretto e inverso, lo script salva hash, pad, reti, UUID, XY, larghezze e forature. L'unico oggetto esplicitamente variato è la PTH EXP_GPIO0 `40b10549-304f-40ad-ad22-2c13ee8bac30` a (68,900; 2,050) mm, entro x68,60–69,20 e y1,75–2,35 mm. Lo script varia diametro esterno e utensile sullo stesso oggetto. RX resta a (68,500; 2,835) mm. Il confronto integrale dei record verifica footprint, contorno, fori meccanici, piste, vie estranee, definizioni delle zone e regole. La prova GPIO0 precedente aveva lasciato il diametro a 0,600 mm e il foro a 0,300 mm. La revisione MEMORY K3 riguardava invece l'allargamento del solo land a foro fisso. [Preimmagini](preimages-pth.json) · [Delta inversibile](resize.py)

## Connettività e ritorni

| PCB ricaricato | SHA-256 | Partizioni di pad | Firme DRC | GPIO0 su In2 senza riferimento In1, µm² |
|---|---|---:|---:|---:|
| Padre adottato | `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` | 899 | 121 | 446.016,513 |
| A · coupon GPIO0 + RX, con dorsale e USB | `63b343afc55f80270e900ab4c100419e4ee8755ba7cdb3b8d93fc25b060f6e07` | 900 | 122 | 452.086,071 |
| B · stessa posa, via GPIO0 ridotta | `9df59010c07710e1edaa010703f714514bcfa7fc31534a3d3a535f416608433c` | 900 | 122 | 431.152,665 |
| Inverso B → A | `63b343afc55f80270e900ab4c100419e4ee8755ba7cdb3b8d93fc25b060f6e07` | 900 | 122 | 452.086,071 |

Il confronto per tipo, severità, UUID e XY dà zero firme perse o aggiunte fra A, B e inverso. L'unica firma oltre le 121 del padre è la `via_dangling` RX `8a0b447f-b1b3-5eb8-9bc9-059be9238039`. Il confronto per rete conserva le 287 aperture. Il replay rigenera le partizioni del padre con il selettore ricostruito separatamente e le confronta con tutte e 900 le partizioni A/B/inverso. Passano 921 coppie pregresse (917 + quattro C1612/R1503) e quattro USB per ciascuna delle tre copie. Il controllo fisico conserva insieme J3.27, U1.K2, U8101.2 e R8103.1, e separatamente C8102.1, U8101.5 e J3.1–8 su +5V_ADDON. Nel delta A/B le relazioni perse e ripristinate sono entrambe zero. Le tre relazioni GPIO0 e le sedici relazioni +5V_ADDON ripristinate nei due lotti precedenti restano connesse.

La misura usa l'unione dell'intera larghezza di tutte le piste GPIO0 su In2, conteggiando una sola volta le sovrapposizioni ai giunti. Si recuperano **20.933,406 µm²** rispetto ad A, con **14.863,848 µm²** di margine sulla soglia di 446.016,513. Sotto le 8.197 piste preesistenti e sotto il lancio RX la perdita aggiuntiva rispetto ad A è **0 µm²**. Il vuoto terminale RX di 100.299,500 µm² resta entro 450 µm dal centro del foro.

Su ciascuno dei due piani In1/In4 il refill produce 119.240,128 µm² di XOR. Di questi, 119.240,105 µm² cadono fuori dal rettangolo del rame esplicito, che delimita la vecchia corona. La parte di piano persa è 0,015 µm² per strato, fuori dalle piste controllate. Il rettangolo d'ingombro dell'XOR arriva a x23,676–85,705 e y1,550–2,935 mm. Resta disgiunto da entrambe le finestre U2 attive anche in ordinata. [Misure sui poligoni, per piano](verification.json)

## Fabbricazione nominale

I sei Gerber mostrano la corona Ø0,500 mm al centro GPIO0. Il confronto Excellon conserva tutti i comandi e gli utensili degli altri colpi, inclusi fori meccanici e asole. Al solo centro GPIO0 il colpo metallizzato passa da Ø0,300 a Ø0,200 mm. [Gerber e Excellon](cam-pth.zip) · [Minimi per strato e oggetto](cam-pth.json)

| Misura sulla copia B | Minimo CAD | Margine |
|---|---:|---:|
| Corona GPIO0 – GND In1/In4 | 200,499 µm | +0,499 µm su 200 |
| Corona GPIO0 – pista EXP_GPIO1 su In2 | 250,000 µm | +50,000 µm su 200 |
| Foro GPIO0 – land estraneo più vicino, PTH EXP_I2C_SDA | 538,510 µm | +288,510 µm su 250 |
| Foro GPIO0 – rame estraneo, inclusi i piani | 350,499 µm | +100,499 µm su 250 |
| Anello nominale su tutti i sei strati | 150 µm | 125 µm residui con 25 µm di disassamento |

Dopo il disassamento ipotetico restano 25 µm per la somma di metà maggiorazione del diametro foro e arretramento del rame prima del minimo di 100 µm. Tolleranze effettive e conferma CAM rimangono aperte.

## Corridoio completo e inventario

Il replay riconcilia l'[inventario fisico del padre](../gpio0-rx/parent-groups.json) con il DRC ricostruito dopo refill. Le 189 reti aperte comprendono 476 gruppi fisici, per 287 unioni mancanti. La tabella classifica le 41 aperture di competenza o d'interfaccia censite per questa sezione. [Reti e marker per UUID e XY](../inventario.json)

| Gruppo | Aperture | Esito |
|---|---:|---|
| LCD | 0 | Verificata la continuità, inclusi RESET e MOSI. Qualifica del timing aperta. |
| Espansione UART | 2 | Verificato J3.26–corona RX su B.Cu. U1.Y25, U1.Y26 e J3.25 bloccati nelle rispettive finestre. |
| Altra espansione | 6 | EXP_GPIO2/3 e SPI MISO/CS1 richiedono l'escape U1 fuori delega. Per ADDON_USB_DP/DM servono entrambi i lanci SoC e il corridoio differenziale con riferimento. |
| Comandi | 4 | DEBUG_TX, RECOVERY_ADC e un ramo RESET_N arrivano a U1 fuori delega. Il secondo ramo RESET_N arriva a U4 nella riserva POWER. |
| I²C lento | 4 | I²C0 SDA/SCL hanno due aperture lato SoC e due lato U10. Lo screening non trova centri PTH nelle uscite U10.B1/A3. Le sei dorsali storiche a U10 fisso risultano bloccate. L'unico accesso intermedio trovato lato passivi coincide per i due rami. |
| Quarzo | 6 | Due aperture lato SoC, quattro locali. Le pose compatte del lotto Y1 dedicato superano il tetto di carico di 12 pF anche a 0 pF/pin (13,05/12,40 pF stimati sugli stack 3313/7628). Il margine di avvio è aperto. |
| GND | 10 | Sette aperture coinvolgono U1, tre U8001. Il ritorno GPIO0 recuperato è quantificato sopra. |
| Interfacce adiacenti | 9 | +3V3_IO (3), PMIC_SLEEP (2), PMIC_INT_N e THERMAL_SHUTDOWN richiedono POWER o escape U1. CHASSIS (2) richiede J2/Ethernet e la verifica di isolamento. |

Dopo la prova prioritaria è stato esaminato un lancio con curve libere su F.Cu, distinto dai segmenti rettilinei da J3.25 della consegna precedente. Lo screening poligonale usa PTH Ø0,450/0,200 mm con proiezione di raggio 425 µm dentro la rispettiva finestra. Per UART verifica piste da 200 µm e un caso diagnostico da 76,2 µm. Il controllo positivo recupera il centro RX esistente da J3.26. Per J3.25, U1.Y25/Y26 e U10.B1/A3 l'area ammissibile dei centri è zero già prima del vincolo di raggiungibilità frontale. Su questi cinque pad anche l'omissione virtuale di un singolo oggetto instradato a pad fissi non scopre alcuna regione di almeno 1 µm². La verifica è geometrica, limitata alle finestre quotate, con rilassamento di 1 µm e senza imporre gli ulteriori vincoli di foratura e keepout. Lo screening non ha rimosso rame. Per estendere il corridoio occorrono una finestra di uscita e ripristino lato SoC e una nuova finestra TX al connettore che includano l'intera proiezione della transizione. [Finestre, risultati e controllo positivo](launches.json) · [I²C pregresso](../dorsale/README.md)

## Riproduzione

Dalla radice del feature, con KiCad CLI/pcbnew 10.0.7, Python 3 e Git, eseguire il replay in una directory vuota. Ricostruisce le librerie, il padre e il controllo USB dai blob di progetto. Con runtime isolato, `KICAD_CLI` e `KICAD_PYTHON` indicano i wrapper locali e `CAD_REPLAY_ROOT` è il percorso di output visibile a KiCad.

```bash
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/gpio0-pth
bash "$kit/replay.sh" "$(mktemp -d)"
```

Il replay finale in directory nuova è durato 46 s (0,0128 h, 19:17:31–19:18:17 UTC). Ha riprodotto byte per byte il combinato, il rollback, l'inventario, i rapporti e l'archivio CAM. La finestra CAD misurata dalla prima esecuzione al termine del replay finale è stata di 429 s (0,1192 h, 19:11:08–19:18:17 UTC), incluse analisi, preparazione e verifiche intermedie. Sono tempi trascorsi sul server.

SECTION-MEMORY risulta sospesa a `b01aa057`. Il suo risultato storico F3 isolato, U2.F3–L403.2 senza via U3, è 286 aperture e 265,389 µm foro–U2.G3 (+15,389 µm su 250). Il suo combinato con U3 resta a 285 aperture. La relativa revisione CAM rimane separata da questa prova PERIPHERALS.
