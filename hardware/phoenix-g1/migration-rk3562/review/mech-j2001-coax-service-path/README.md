# MECH-J2001-COAX-SERVICE-PATH

Il coassiale può raggiungere il bordo sud nella geometria di studio con la figlia montata. Il percorso sud-ovest conserva **0,293 mm** di gioco sul corpo modellato di FB2001 e **0,277 mm** usando i courtyard come ingombri. Il raggio minimo garantito dal modello è **4,838 mm** per il cavo di riferimento da **1,13 mm**, il cui minimo documentato è **4,50 mm**. Per la corsa verticale di studio da **1,00 mm**, la sequenza di servizio prevede di rimuovere prima la figlia. Il limite viene dal suo lato inferiore sopra il plug. [Scheda del cavo Delock 89607](https://en.dcp.lv/rf-radio-frequency-technologies/antenna-cables/89607-delock-antenna-cable-mhf-u-fl-lp-068-compatible-plug-mhf-u-fl-lp-068-compatible-plug-10-cm-1-13-delock/221007/2/p) · [Catalogo Hirose U.FL, pp. 9, 32–33](https://www.hirose.com/en/product/document?clcode=CL0321-1456-0-19&documentid=ed_U.FL_CAT&documenttype=Catalog&lang=en&productname=U.FL-LPHF6-062N2D-A-250&series=U.FL#page=9)

## Perimetro e dati

- Prenotazione phoenix-server sul solo branch `feature/mech-j2001-coax-service-path`. Il lock del lotto e la riga BACKLOG concordano su worktree, modalità di sola lettura, finestra x47–70, y14–40 e padre Git `3eda6217b54404c3e921cfa32339a225e535250c`. La prenotazione `cdf059fb0571341d2f3031a91fdfd1dea84cdcf3` coincide con il riferimento locale `origin/hardware`. Le risorse delle altre prenotazioni sono consultate come dati di geometria.
- Manifest SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il replay verifica su copie private PCB, progetto, regole e coupon della figlia contro i byte del padre. [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json)
- Z = 0 è la faccia superiore della base. J2001 è a (53,000; 17,500) mm. In F.Cu, pad 1 WIFI_ANT a (53,000; 19,025), pad 2 GND a (51,525; 17,500), pad 3 GND a (54,475; 17,500). I pad e il rame frontale appartengono al piano Z = 0 del modello. Edge.Cuts conferma l'uscita a y = 40,000. Il JSON conserva UUID, inviluppi F.Fab/F.CrtYd e ostacoli XYZ. [Evidenza](evidence.json)
- Intervallo J3 effettivo **3,613021–3,736979 mm** per la media degli appoggi, con dislivello 0,035 mm, pendenza trasversale 0,001 mm/mm e flessione locale ±0,003 mm. Si addebita una sporgenza inferiore di 0,500 mm su tutta la figlia. Il minimo globale dell'inviluppo risultante è Z = 3,074 mm. H8101/H8102 sono fuori dalla finestra e fissano il datum del piano. H8105 è modellato come inviluppo verticale fino a Z = 5,00 mm. La piastra è quella da 14,10 × 15,80 mm con faccia inferiore a Z = 1,891 mm nel caso basso. Il tetto assunto del dissipatore è Z = 4,00 mm. La riserva termica 18 × 18 mm è una sagoma di pianificazione a cui il progetto non assegna altezza. [Consegna J3](https://github.com/alpacx/phoenix/tree/e1abf9dcb8035a9465019007889685213faec7b2/hardware/phoenix-g1/migration-rk3562/review/mech-j3-mating-z-window) · [Consegna TIM](https://github.com/alpacx/phoenix/tree/ff0a8cd69d27f525aef81b7067146a3f4642f772/hardware/phoenix-g1/migration-rk3562/review/mech-u1-tim-z-budget)

## Percorso fino al bordo

Le coordinate sono in mm. L'uscita è ruotata di 21° da +Y verso −X. Il percorso flessibile inizia 2,50 mm lungo l'asse di uscita. In pianta procede in linea retta fino a s = 3,00 mm, gira su un arco tangente di raggio 12,00 mm fino a s = 7,398 mm e prosegue lungo +Y. Il rialzo in Z è una mezza cosinusoide di ampiezza 1,60 mm fra s = 2,50 e 10,50 mm. Il limite combinato della curvatura 3D comprende l'arco e il rialzo simultanei. I campioni a passo ≤0,02 mm applicano una detrazione di ≤0,011 mm per il tratto intermedio e di 0,10 mm per l'errore di posa, oltre al raggio del cavo.

| Sezione | X | Y | Z |
| --- | ---: | ---: | ---: |
| Inizio cavo flessibile | 52,104 | 19,834 | 2,100 |
| Inizio arco | 51,925 | 20,301 | 2,115 |
| Fine arco | 51,128 | 24,601 | 3,176 |
| Fine rialzo | 51,128 | 27,703 | 3,700 |
| Attraversamento bordo | 51,128 | 40,000 | 3,700 |

| Variante | Gioco con figlia | Gioco senza figlia | Limite con figlia |
| --- | ---: | ---: | --- |
| Sud diretto | 0,183 | 0,232 | Lato inferiore figlia |
| Sud-est, 21° | −0,120 | 0,459 | Bordo inferiore figlia |
| Sud-ovest, 21° | 0,293 | 0,293 | FB2001 |
| Sud-ovest, asse iniziale abbassato a 2,050 mm | 0,243 | 0,243 | FB2001 |

Il limite lungo la soluzione è presso (51,918; 20,319; 2,117). Per il corpo FB2001 si assume quota montata ≤1,150 mm e si usa il rettangolo F.Fab. Gli altri tetti usati sono in `model_obstacles_xyz`, inclusi 1,350 mm per Y2001, 3,000 mm per L501 e 1,200 mm per C2001. I riferimenti senza altezza specifica ricevono il tetto di studio di 2,200 mm. Il plug innestato è modellato con una scatola di riserva x51–55, y15,50–20 e z1,40–2,55. Questa conserva 0,325 mm verso C2001 e 0,424 mm verso la figlia dopo l'errore di posa. L'altezza dell'asse all'inizio del cavo flessibile è una condizione esplicita da confermare sul pigtail. La quota di 2,55 mm rappresenta il corpo innestato alto del lotto J3.

Per il fissaggio si è provato un fermo apribile con inviluppo racchiuso in una sfera di raggio 1,00 mm sul rettilineo finale. La posa a (51,128; 39,500; 3,700) lascia 1,590 mm a R2203. La posa esterna a (51,128; 41,500; 3,700) lascia 2,892 mm dalla base, prima di considerare il case. Entrambe richiedono un supporto dell'assieme accessibile. Lo svincolo precede lo sgancio per liberare il cavo e ridurre il carico sul plug.

## Estrazione e sequenza

Hirose prevede l'aggancio sotto la flangia e la trazione lungo +Z. La corsa di 1,00 mm è una quota di screening. Il catalogo descrive direzione e utensile. La corsa **effettiva** di disinnesto resta da misurare sul plug scelto.

- Con la figlia montata, sul tassello di 1,00 mm² del cappello modellato (x53,25–54,25, y17,00–18,00) il primo ostacolo verticale è l'inviluppo inferiore della figlia a **(53,250; 18,000; 3,078)** nel caso basso. Qui il cappello alto tocca dopo **0,528 mm** di corsa, con **0,178 mm** utilizzabili se si riservano 0,10 mm alla posa e 0,25 mm al gioco. Il deficit è **0,822 mm**, e resta almeno **0,628 mm** al limite alto dello scenario. Il prisma libero sopra il tassello è tra **0,528 e 0,722 mm³** contro **1,350 mm³** richiesti. Sono limiti del canale verticale locale, calcolati anche concedendo una presa ideale dell'estrattore.
- Quattro accessi laterali con scatole d'ingombro della sezione locale del manico incontrano almeno un corpo. I primi gruppi di corpi nella finestra sono FB2001/Y2001/C2001 da sud, C423/L1001 da est, L402/C423 da nord e la piastra/U1 da ovest. Dopo la rimozione della figlia, l'approccio dall'alto lascia **21,750 mm³** nel prisma da 5 × 3 mm fra Z = 2,55 e 4,00 e **0,300 mm** di margine minimo dall'inviluppo di C423 nel modello locale della testa. Il prisma verifica la corsa e la riserva in Z. La forma dei ganci, la presa reale sotto la flangia e l'ingombro dell'intera impugnatura richiedono la prova d'assieme.
- Sequenza studiata: aprire il fermo, sollevare la figlia lungo l'asse di J3, avvicinare l'estrattore compatibile dall'alto, agganciare la flangia ed estrarre verticalmente. Il cavo sud-ovest si alza all'esterno del contorno della figlia. Prima di qualificare la sequenza occorre riscontrare quote del cavo e dei corpi montati, percorribilità della rimozione nel case e gioco dei ganci sul campione. Il percorso sud-est resta un candidato per la sola geometria senza figlia.

## Riproduzione

Dalla radice del worktree, con Python 3 e i commit di consegna locali.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/mech-j2001-coax-service-path
python3 -B "$r/audit.py" | diff -u "$r/evidence.json" -
git diff --check
```

Replay coincidente byte per byte. DRC e selettore USB riconciliati con gli archivi dello stesso hash: **289 aperture, 121 firme `via_dangling`, 917 coppie e 4 verifiche USB**. CLI e binding KiCad assenti sul server. **Zero chiusure elettriche**. Nessuna prova fisica. File di lotto locali al worktree.
