# DFM-PANEL-VSCORE-WINDOW

**Studio completato. Finestra comune vuota per il V-cut standard JLCPCB a rame fisso.** Su entrambi i lati il rame GND arriva a 0,2505 mm dalla linea di incisione. Occorrono almeno **0,1495 mm di arretramento locale** per raggiungere la quota pubblicata di 0,40 mm. Un processo speciale dovrebbe accettare esplicitamente la distanza nominale di 0,2505 mm con registrazione e separazione documentate. [Standard V-cut JLCPCB](https://jlcpcb.com/blog/v-cut-panelization-standards)

## Base e perimetro

Prenotazione in sola lettura `1647f97cd97c1f2e3d07be638aa77b6280438256` sul padre Git `a6a0b22623d69bffe02b3505b5f3545f982e446a`. Branch e riferimento locale `origin/hardware` coincidono con la prenotazione. Inventario e modello sono derivati da una copia privata del PCB LCSC.

| Risorsa | SHA-256 |
| --- | --- |
| Manifest LCSC | `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` |
| PCB LCSC | `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` |
| PCB padre del manifest | `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` |

Edge.Cuts misura 90 × 40 mm. L'esame copre x = 0–90 mm e le fasce interne y = 0–1,5 e 38,5–40 mm. La regola CAD rame–bordo è 0,25 mm. Il requisito del fornitore si applica al centro nominale del V-cut ed è indipendente dalla distanza tridimensionale tra rame e lama.

## Geometria ai due bordi

| Strato | Distanza minima o limite inferiore a y = 0 | Distanza minima o limite inferiore a y = 40 |
| --- | ---: | ---: |
| F.Cu | 0,255 · R201.2 | 0,525 · C1304.2 |
| In1.Cu | 0,2505 · GND | 0,2505 · GND |
| In2.Cu | 0,270 · via | 0,500 · pista |
| In3.Cu | 0,270 · via | 0,600 · pista |
| In4.Cu | 0,2505 · GND | 0,2505 · GND |
| B.Cu | 0,270 · via | 0,675 · pista |

I testimoni dei due piani riempiti, in coordinate esatte del PCB, sono (0,3245; 0,2505) e (0,3245; 39,7495) per In1.Cu e In4.Cu. Sul bordo y = 0 entrano nel bilancio di arretramento anche R201.2 (rame frontale presso x = 27,790; y = 0,255, deficit 0,145 mm) e l'anello della via centrata a (70,550; 0,495), con deficit nominale di 0,130 mm dove l'anello è presente. Il report identifica UUID, strato e riquadri. L'arretramento di 0,1495 mm è il minimo locale fissato dai piani, prima delle tolleranze CAM.

Sono stati trovati 297 e 74 oggetti rame nelle due fasce, esclusi i piani, 19 e 3 fori PTH (vie comprese), zero NPTH nelle fasce e 12 e 4 courtyard. Il bordo foro più vicino è a 0,395 mm a y = 0 e a 1,050 mm a y = 40. Il calcolo include i fori PTH e NPTH della scheda e usa riquadri conservativi per pad, piste, vie, forature e courtyard. Per i piani usa i poligoni riempiti effettivi. I 40 contatti di J3 e i quattro pad di ancoraggio sono inventariati. Il rame di J3 arriva a 0,815 mm da y = 0. TP2.1 ha 1,000 mm da y = 0, TP4.1 ha 1,000 mm da y = 40 e TP6.1 ha 2,100 mm da y = 40, fuori dalla fascia da 1,5 mm.

## Profondità e spessore residuo

La sezione usa due V ideali con uguale profondità **d** per faccia. A profondità **z** dalla faccia di ingresso la semilarghezza della lama è `(d − z) × tan(angolo incluso / 2)` fino alla punta. Il modello calcola la distanza euclidea dal fianco, dalla bocca o dalla punta rispetto alla quota più vicina del rame, su tutti e sei gli strati. Via e metallizzazioni passanti hanno un limite conservativo continuo. Lo spessore residuo misurato in Z è `T − 2d`. Il disallineamento è rappresentato dalla massima traslazione verso l'interno per faccia, con il caso peggiore valutato su entrambe le facce e guide. Le sezioni usano gli spessori di rame documentati e riscalano i dielettrici di entrambi gli stackup di studio a T = 1,44–1,76 mm. Il PCB LCSC dichiara 1,60 mm senza una stratigrafia di produzione assegnata. [Stackup di progetto](../stack-high-speed.md)

Valori nominali per T = 1,60 mm. Il bersaglio indicativo del fornitore, residuo circa T/3, corrisponde a d = 0,5333 mm per faccia. In tabella gli intervalli sono limiti di solo rame e fori, prima dei vincoli di separazione e del fabbricante.

| Lama e registrazione | Profondità massima per faccia (mm) | Residuo minimo (mm) | Margine minimo a T/3 (mm) |
| --- | ---: | ---: | ---: |
| 25°, allineata | 0,69916 | 0,20168 | 0,13676 |
| 25°, scarto 0,10 mm centrato, fino a 0,05 mm verso l'interno | 0,47362 | 0,65275 | 0,08676 |
| 25°, 0,10 mm verso l'interno su una faccia | 0,24809 | 1,10382 | 0,03676 |
| 45°, 0,10 mm verso l'interno su una faccia | 0,13278 | 1,33444 | 0 · intersezione |
| 60°, allineata | 0,26847 | 1,06306 | 0 · intersezione |

Il limite di profondità è fissato dal fronte di R201.2 a y = 0. Con 25° e lame allineate il modello geometrico permette d > 0 fino a 0,69916 mm su entrambe le guide. Se il processo controlla un unico valore di residuo su tutta la tolleranza di spessore, la fascia geometrica è 0,36168–1,44 mm, con il limite superiore escluso per incidere anche il pannello più sottile. Per conservare un residuo T/3 servono al massimo **0,02494 mm** di errore verso l'interno per faccia sull'intero intervallo di T, oppure **0,04988 mm** complessivi se lo scarto è centrato sulle due facce. Lo scenario centrato da 0,10 mm richiederebbe quindi una riduzione di almeno 0,05012 mm dello scarto, prima di budget per punta reale e tolleranza di profondità. La geometria ideale con lame allineate supera il test di 0,10 mm, ma entrambi i piani restano sotto la quota nominale di 0,40 mm dal centro del taglio. Nessuna combinazione di profondità, angolo e allineamento recupera tale deficit a linee fisse.

## Separazione con componenti montati

Gli inviluppi quotati ai datum fissi hanno distanze minime dall'asse più vicino di 15,230 mm per J1, 11,855 mm per J2 e 0,915 mm per J3. Il modello di guida rettangolare senza attrezzaggio, piegata verso l'esterno fino a 90° attorno al centro del residuo sullo spessore da 1,76 mm, può invadere al massimo 0,880 mm con lame allineate. J3 ha almeno 0,035 mm nel modello allineato, mentre con un limite di 0,05 mm di intrusione addizionale il test conservativo del suo ingombro non passa.

Il vincolo complessivo è più stretto per i passivi. F.CrtYd di R201 arriva a y = 0,080 mm, x = 27,345–29,255 mm. Il courtyard di C1304 arriva a y = 39,755 mm. L'inviluppo conservativo della guida a 90° si sovrappone al courtyard di R201 anche con lame allineate. Per R201, il rientro di guida e attrezzaggio deve essere complessivamente inferiore a 0,080 mm per dimostrare gioco positivo con il suo courtyard. Nel modello a perno centrale e lame allineate il solo movimento della guida raggiunge il budget a circa 5,22° sul pannello più spesso. Il confronto con i courtyard individua la zona da verificare con corpi effettivi, attrezzaggio e cinematica del separatore. La guida da 90° è un inviluppo di controllo, senza una misura di collisione fisica o una garanzia di rottura del residuo.

## Riproduzione

Dalla radice del worktree, con Python 3 e sola libreria standard.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-panel-vscore-window
work=$(mktemp -d)
python3 -IB "$r/audit.py" "$work/audit.json"
cmp "$work/audit.json" "$r/audit.json"
```

[Inventario e bilanci numerici per guida, faccia e quota](audit.json) · [Script](audit.py) · [Inviluppi quotati LCSC](../mech-connector-envelopes/README.md)

Le evidenze LCSC archiviate riportano 121 segnalazioni DRC, 917 coppie di pad e quattro verifiche USB. KiCad CLI e pcbnew non sono disponibili nell'ambiente, quindi sono stati verificati riferimenti e hash delle evidenze e riprodotto il modello geometrico. Restano 289 unioni minime aperte su 189 reti, con zero chiusure e nessun ripristino necessario perché la geometria di origine è identica per hash. La consegna rimane locale e riguarda solo questo studio. [Checkpoint LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)
