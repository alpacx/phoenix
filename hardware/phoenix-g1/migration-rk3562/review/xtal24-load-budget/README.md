# XTAL24-LOAD-BUDGET

Analisi in sola lettura completata. Con C1501/C1502 da 20 pF ±5%, nessuno dei due stackup sostiene i sei raccordi a pad fissi al limite di carico di 12 pF nel modello. Anche il coupon storico con i condensatori vicino a Y1 esaurisce il budget nel caso di progetto. Il punto di ripresa è un loop compatto con carichi da ricalcolare, seguito dalla misura di avvio.

## Base e verifiche

Prenotazione `9bfbcfa1e51442eba3f58ba1f1c21194f233e377` su `feature/xtal24-load-budget`, presente anche nel riferimento locale `origin/hardware` e riletta nel worktree `hardware`. Padre Git `7b8b04dbe32ef065e2f1206f666845804129f5c0`, coincidente con il lock di phoenix-server per questo worktree. Il rettangolo x18–50, y25–39 mm sui sei strati comprende l'escape U1, che ha una prenotazione separata. Il lotto autorizza la sola analisi a oggetti fissi. [Registro](../../BACKLOG.md)

La copia temporanea del PCB ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, uguale al manifest LCSC. Il report estrae dal DRC i sei raccordi e riconcilia gli UUID con il PCB. Le evidenze archiviate riportano 289 aperture su 189 reti, 121 `via_dangling`, 917 coppie di layout e quattro del selettore USB. Il checkpoint conserva R1502.1–R1501.1 e i gruppi GND di C1501.2, C1502.2, Y1.2 e Y1.4. KiCad CLI e pcbnew erano assenti nell'ambiente. Questi controlli di baseline sono verifiche degli archivi e dei loro riferimenti, senza un nuovo DRC. Aperture del quarzo 6→6, aperture globali 289→289, zero chiusure, nessun oggetto spostato. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) · [DRC](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/drc.json) · [Continuità](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/verification.json) · [USB](../../experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/usb.json)

## Modello del carico

Y1 è JWT CF4024M00012T8188040, 24 MHz, carico nominale 12 pF, ESR massimo di catalogo 40 Ω. C1501 e C1502 sono C0G da 20 pF ±5% (19–21 pF prima della deriva termica). R1502 è il feedback da 1 MΩ fra XIN e XOUT, come riportato sul PCB LCSC e nello schema integrato. R1501 è il resistore serie da 22 Ω fra XOUT e XTAL24_DRIVE. A 24 MHz, 22 Ω è circa l'8% di |Xc| per 24 pF. Per lo screening a capacità concentrate si conteggia quindi tutta XOUT sul lato Y1.3, inclusi i 4,121 mm frontali esistenti fra R1502.1 e R1501.1. R1501 va mantenuto esplicito nella verifica dinamica. [Distinta locale](../../../reports/bom-2026-11-18/BOM-attuale.md) · [Y1](https://www.lcsc.com/brand/1155-12338.html) · [C1501/C1502](https://jlcpcb.com/partdetail/1906-0402CG200J500NT/C1554)

Per le capacità totali A e B dei due nodi verso massa, il carico visto da Y1 è `C_L = A*B/(A+B) + C_ab`. Si assume `C_ab = 0,25 pF` di accoppiamento diretto e si riservano 0,50 pF per lato per pad, discontinuità, vie e altra capacità locale. Sono ipotesi di studio. I PDF RK3562 locali identificano clock e pin. Nel materiale disponibile manca un limite quantitativo verificato per capacità dei pin o resistenza negativa di avvio. Il modello varia quindi la capacità effettiva di ciascun pin fra 0, 1 e 2 pF. A carichi bilanciati, con i condensatori al massimo di 21 pF, sono disponibili 2,50 pF per lato per tutti i parassiti a massa, ossia 2,00 pF dopo la riserva fissa e prima di sottrarre la capacità del pin e il rame. Il caso asimmetrico si ottiene da `A ≤ T*B/(B−T)` con `T = 11,75 pF` e `B > T`. I 12 pF sono il riferimento nominale usato come tetto di screening. Il limite inferiore di carico dipende dal budget in ppm e dalla curva di pulling di Y1. [Datasheet RK3562](../../../reference/rk3562-datasheet-v2.1.pdf) · [Schema di riferimento](../../../reference/rk3562-oomwoo-reference.pdf)

## Raccordi e lunghezze ammissibili

Per la pista da 0,20 mm prevista dalla regola non DDR si usa `C'=sqrt(ε_eff)/(c Z0)`, a partire dalle sezioni elettrostatiche 2D archiviate. Per ogni stack si applica uno scarto di studio del 20%. All'interno, il limite alto include il caso con rame equipotenziale allineato sullo strato segnale opposto. F.Cu/B.Cu si riferiscono rispettivamente a In1/In4. In2/In3 stanno fra i due piani. In1 e In4 sono riservati alla massa e hanno lunghezza autorizzata pari a zero. Il calcolo presuppone riferimenti continui e usa una riserva concentrata per i contributi 3D. Vuoti del piano, accoppiamenti reali e capacità delle vie richiedono estrazione sulla geometria futura. Il 20% è una sensibilità del modello, separata dalle tolleranze di fabbricazione. [Stackup](../stack-high-speed.md) · [Sezioni 2D](../../experiments/phy-power-parallel/usb-ddr-stack-simulation.json)

| Stack | F.Cu/B.Cu, basso – nominale – progetto (pF/mm) | In2/In3, basso – nominale – progetto (pF/mm) |
| --- | ---: | ---: |
| 3313 | 0,111 – 0,138 – 0,166 | 0,077 – 0,096 – 0,188 |
| 7628 | 0,076 – 0,094 – 0,113 | 0,085 – 0,106 – 0,157 |

Ogni riga riporta una quota uguale del budget di lato, con 1 pF per pin. Le triple indicano **pF disponibili / mm su F.Cu o B.Cu / mm su In2 o In3**. Sul lato uscita è già sottratto il rame esistente (0,684 pF sul 3313 e 0,467 pF sul 7628). Il JSON riporta anche i casi 0 e 2 pF per pin e il deficit con segno. Per una pista mista si sommano i prodotti di ogni lunghezza per il rispettivo C′. Le quote si possono ripartire fra rami dello stesso lato mantenendo il bilancio totale.

| Raccordo | Rete | Riferimento a pad fissi (mm) | Coupon / confronto (mm) | 3313 | 7628 |
| --- | --- | ---: | ---: | ---: | ---: |
| Y1.1–R1502.2 | XIN24M | 6,763 | 6,763 | 0,333 / 2,009 / 1,776 | 0,333 / 2,941 / 2,125 |
| Y1.1–C1501.1 | XIN24M | 11,932 | 1,444 | 0,333 / 2,009 / 1,776 | 0,333 / 2,941 / 2,125 |
| R1502.2–U1.AG25 | XIN24M | 12,721 | 12,721 via R1502.2 oppure 16,286 diretti Y1.1–AG25 | 0,333 / 2,009 / 1,776 | 0,333 / 2,941 / 2,125 |
| Y1.3–C1502.1 | XTAL24_DRIVE | 17,359 | 1,499 | 0,105 / 0,636 / 0,562 | 0,178 / 1,568 / 1,133 |
| R1501.2–Y1.3 | XTAL24_DRIVE | 10,302 | 10,302 | 0,105 / 0,636 / 0,562 | 0,178 / 1,568 / 1,133 |
| U1.AF25–gruppo R1501.1/R1502.1 | XOUT24M | 12,731 | 12,731 | 0,105 / 0,636 / 0,562 | 0,178 / 1,568 / 1,133 |

Le distanze a pad fissi sono fra centri, salvo AF25, per il quale si misura dal centro al punto più vicino sull'asse di una delle cinque piste XOUT. AG25 è a (48,50; 26,50), AF25 a (48,50; 26,00), Y1.1 a (33,40; 32,60) e Y1.3 a (35,60; 30,90) mm. Queste distanze rappresentano le topologie indicate, con proiezione rettilinea e senza deviazioni. Una diramazione diversa può condividere rame. Il coupon adopera le lunghezze di rame archiviate per i due soli condensatori e il ritorno C1502.2 da 0,613 mm. Gli altri rami restano stime, inclusa l'alternativa con uscita AG25 diretta verso Y1. Il vecchio confronto da 23,278 mm sul lato uscita passava per il centro di R1501.1. Qui si considera anche l'attacco al rame già esistente. [Coupon locale](../../experiments/phy-power-parallel/soc-crystal-333-local-load-coupon.json) · [Prova di trasferimento](../../experiments/phy-power-parallel/soc-crystal-320-load-bank-transfer.json)

## Confronto del corridoio completo

I risultati seguenti assumono che il nuovo rame stia su F.Cu, con il coefficiente di progetto e 1 pF per pin. La soglia è la capacità uguale che si potrebbe aggiungere su ciascun pin al corner alto da 21 pF. Quando è negativa, il modulo è quanto va tolto in egual misura da entrambi i lati. I casi su B.Cu usano la stessa sezione teorica. Le ipotesi In2/In3 nel JSON peggiorano il margine quando si applica il caso di rame adiacente allineato.

| Stack | Geometria | C_L basso / nominale / alto (pF) | Margine alto a 12 pF | Soglia uguale per pin |
| --- | --- | ---: | ---: | ---: |
| 3313 | Pad fissi | 13,63 / 14,13 / 14,63 | −2,63 pF | −4,25 pF |
| 3313 | Coupon, XIN via R1502.2 | 12,55 / 13,05 / 13,55 | −1,55 pF | −2,10 pF |
| 3313 | Coupon, XIN diretto | 12,70 / 13,20 / 13,70 | −1,70 pF | −2,40 pF |
| 7628 | Pad fissi | 12,64 / 13,14 / 13,64 | −1,64 pF | −2,28 pF |
| 7628 | Coupon, XIN via R1502.2 | 11,90 / 12,40 / 12,90 | −0,90 pF | −0,80 pF |
| 7628 | Coupon, XIN diretto | 12,00 / 12,50 / 13,01 | −1,01 pF | −1,01 pF |

Anche con il C′ frontale basso del 7628, il caso a pad fissi esaurisce il budget già prima di aggiungere capacità ai pin (soglia −0,86 pF/pin). Il coupon sullo stesso stack raggiunge una soglia di +0,13 pF/pin con il coefficiente basso, che scompare al coefficiente di progetto. Con pin da 1 pF e tolleranza ±5%, il massimo valore nominale di due carichi uguali nel caso di progetto frontale vale 15,00/16,88 pF a pad fissi (3313/7628) e 17,05/18,28 pF con i soli condensatori nella posa storica. Questi valori sono limiti di capacità al corner alto, senza verifica della frequenza, del margine di avvio o di un percorso fisicamente instradabile.

## Misura che decide l'autorizzazione

Su un prototipo rappresentativo, ricavare il carico effettivo con estrazione o misura delle capacità ai nodi e verificare la frequenza senza caricare XIN/XOUT con una sonda passiva convenzionale. Includere il carico della sonda o usare un'uscita bufferizzata. Misurare l'avvio da alimentazione completamente scarica ai corner di tensione, temperatura e rampa applicabili. Per ogni corner, incrementare una resistenza di prova in serie direttamente a Y1, lasciando R1501 montato, fino alla perdita di avvio ripetibile. Con il valore più basso della soglia fra i corner, stimare la resistenza negativa netta vista da Y1 come `R_aggiunta_limite + ESR_effettivo_del_campione`. Registrare anche tempo di partenza rispetto alla sequenza di reset e potenza dissipata dal quarzo.

Come criterio preliminare usare un margine di resistenza negativa almeno 5× rispetto all'ESR massimo del quarzo nelle condizioni di carico e temperatura applicabili, oltre ai limiti di startup, frequenza e drive da confermare con Rockchip/JWT. Se 40 Ω è il limite applicabile al carico di prova, il criterio corrisponde ad almeno 200 Ω di resistenza negativa netta. Se 40 Ω è la resistenza motional, serve il corrispondente valore a carico, usando il C0 del quarzo o una misura. La prova va eseguita sul loop e i ritorni rappresentativi del fanout prima di autorizzarne l'adozione. [Metodo della resistenza in serie, TI AN100](https://www.ti.com/lit/an/swra372c/swra372c.pdf)

## Riproduzione

Dalla radice del lotto di review:

```sh
python3 budget.py | diff -u budget.json -
```

Lo script usa solo Python 3 e legge il manifest, il DRC, il rapporto di verifica, il coupon e le sezioni 2D archiviati. La copia privata del PCB è temporanea. [Calcolo](budget.py) · [Dati e risultati](budget.json)
