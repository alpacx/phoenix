# MECH-J2-CASE-LOAD-TRANSFER

Per il campione, la configurazione che supera lo scenario usa due battute posteriori per l’inserzione e due anteriori per il tiro, con apertura allargata fra le battute anteriori. Il gioco effettivo è **0,060–0,140 mm su ciascuna battuta**, con obiettivo 0,100 mm e accoppiamento a riposo senza precarico. Con 600 N/mm per battuta e l’appoggio di riferimento, la luce minima calcolata per plug e linguetta è **0,357 mm** fino a 30 N, comprese le azioni oblique applicate 15,41 mm fuori dalla faccia. Il terminale limitante è **J2.14**, a (83,590; 13,370) mm su F.Cu/B.Cu. La reazione stimata arriva a 4,54 N, oppure 4,81 N dimezzando la rigidezza modellata delle alette, rispetto al limite assunto di 6 N.

## Geometria e posa

Le coordinate sono in millimetri, con Z=0 alla faccia superiore del PCB e X positivo verso l’uscita RJ45. Il datum è (76,700; 20,000), rotazione KiCad −90°. J2 ha courtyard frontale x68,240–89,660 e y10,650–29,350. Il rilievo F.Fab nella finestra include i corpi frontali disponibili. J2 stesso è privo di contorno F.Fab. Per J2 il modello usa la sagoma nominale 21,30 × 16,04 × 13,50 della rev. A HanRun, riferita ai riscontri per ottenere la faccia a x89,590 e il retro a x68,290. Il PCB termina a x90,000. I disegni di foratura e i courtyard posteriori verificano i vincoli del PCB e la presenza di componenti sotto il jack. [Disegno HanRun, p. 2](../../../reference/HR911130A.pdf) · [Inventario CAD e geometria](evidence.json)

| Risorsa | Geometria verificata |
|---|---|
| J2.P1–P10 | 10 PTH Ø0,909980 con land 1,524 su entrambe le facce. P1 è quadrato. |
| J2.11–14 | 4 PTH Ø1,100024 con land Ø1,700. |
| J2.SHIELD0/1 | 2 PTH CHASSIS Ø1,700022 con land Ø2,159. Centri a x75,640 e y12,260 / 27,740. |
| Riscontri J2 | 2 NPTH Ø3,250 a x78,700 e y14,290 / 25,720. |
| H8105 | NPTH Ø2,200 a (70,200; 34,000), riferimento dell’appoggio. |

I quattro contatti agiscono sul corpo di J2. I due posteriori hanno normale −X e i due anteriori +X. I centri di contatto sulle facce del jack sono a y12,550 e y27,450, z7,000. Ogni superficie è larga 0,500 in Y e alta 2,000 in Z. I piani delle battute sono a x68,290 − g sul retro e x89,590 + g sul fronte, riferiti alle facce del jack **misurate sul pezzo montato**. Il telaio anteriore mantiene libera l’apertura y12,800–27,200 e z0–14,500 fino a x91,000. Il modello include il labbro del PCB sotto il plug fino a x90,000. I land J2 più vicini ai piani nominali sono P1 a 0,758 mm dal retro e i quattro LED a 5,150 mm dal fronte, misure in proiezione X. Le superfici di contatto stanno a z6–8 e scaricano verso il case attraverso l’alto.

La sagoma mobile assunta per plug e intera corsa della linguetta occupa y14,000–26,000 e z1,200–12,000 lungo la corsa assiale. Il modello sottrae altri 0,400 mm per errore di posa, ingombro del plug e profilo della battuta, oltre allo spostamento elastico calcolato. Verificare sul campione la sagoma reale durante tutta la corsa e la presenza di una striscia di appoggio rigida, esterna alla bocca, ai LED e alla linguetta. La nota dimensionale HanRun ±0,25 mm supera il bilancio di gioco ±0,040 mm. Per ottenere quel gioco serve regolazione o spessoramento sul gruppo montato, con misura a riposo su ciascuna delle quattro superfici. Il modello richiede almeno 0,075 mm di gioco radiale effettivo per riscontro NPTH. Lo spostamento massimo calcolato è 0,065 mm. Il caso con riscontri già a contatto richiede misure di centratura e appoggio sul campione. [Disegno HanRun, p. 2](../../../reference/HR911130A.pdf)

## Modello e confronto

Il modello statico tratta il jack come corpo rigido con tre traslazioni e tre rotazioni. I 16 terminali sono molle traslazionali equivalenti nei rispettivi centri. P1–P10 e LED usano 45 N/mm e limite 6 N. Le alette usano 160 N/mm e limite 18 N. L’appoggio equivalente del PCB usa riferimenti a H8105, rigidezze traslazionali (1500; 1500; 2200) N/mm e rotazionali (24000; 24000; 24000) N·mm/rad. I momenti rappresentano il resto dei vincoli del telaio e del PCB. Le battute sono molle unilaterali lungo X. La soluzione copre tutti i giochi indipendenti nell’intervallo indicato e le forze da 0 a 30 N per ciascuna delle direzioni provate. Si valutano i vertici delle regioni di contatto in cui la risposta è affine, compresi i cambi di contatto. Si verifica anche che le battute opposte restino scariche. Le forze sono applicate a y20 e z7, alla faccia x89,590 oppure a x105,000. Le direzioni normalizzate derivano da (±1; 0; 0) e da (±1; ±0,20; ±0,15).

| Ipotesi a gioco nominale 0,100 mm | Luce minima | Esito di studio fino a 30 N |
|---|---:|---|
| Un solo appoggio sul retro | −0,055 mm al pannello | Nessuna presa di carico in tiro. |
| Quattro battute a 60 N/mm, apertura y13,10–26,90, forza alla faccia | 0,163 mm | Luce insufficiente. |
| Stessa apertura, 600 N/mm, contatto a z3 | 0,286 mm | Passa alla faccia. J2.14 arriva a 5,11 N. |
| Stessa apertura, 600 N/mm, contatto a z7 | 0,277 mm | Passa alla faccia. J2.14 arriva a 3,78 N. |
| Stessa apertura a z7, appoggio H8105 equivalente dimezzato | 0,206 mm | Luce insufficiente. |
| Stessa apertura a z7, leva 15,41 mm | 0,224 mm | Luce insufficiente. Con appoggio al 125% sale a 0,247 mm. |
| Apertura allargata a z7, 600 N/mm, forza alla faccia | 0,433 mm | Passa. |
| Apertura allargata a z7, 600 N/mm, leva 15,41 mm | 0,357 mm | Passa. Con alette a metà rigidezza dà 0,358 mm. |

Per la variante finale la prima battuta entra in presa tra 2,12 e 17,00 N considerando i giochi e i casi riportati sopra, prima di raggiungere il limite dei giunti in ciascuna direzione. Il minimo teorico del carico a battute assenti fra le direzioni con leva scende a 24,04 N con alette a metà rigidezza. I valori sono una verifica comparativa di progetto. Rigidezze, capacità dei giunti, deformazione locale del guscio, distribuzione delle forze di contatto, tolleranze del case e sagoma del plug richiedono riscontro fisico.

## Curva e prova discriminante

In inserzione e tiro assiali, con i giochi portati a 0,140 mm, il modello di riferimento della variante allargata produce la stessa curva fino all’ingaggio. Lo spostamento è quello del punto di applicazione lungo la forza.

| Forza (N) | Spostamento (mm) |
|---:|---:|
| 0,000 | 0,0000 |
| 1,882 | 0,0268 |
| 3,763 | 0,0536 |
| 5,645 | 0,0805 |
| 7,526 | 0,1073, primo contatto |
| 30,000 | 0,1500, con 14,93 N trasferiti alla battuta |

La curva completa per ogni direzione provata è disponibile in `curve_at_max_gaps`. Con gioco assiale 0,060 mm su entrambe le battute, il primo contatto assiale è a circa 3,23 N e 0,046 mm. [Curve e verifiche](evidence.json)

Usare **30 N** come carico discriminante dello studio, con una rampa quasi statica in inserzione e in tiro. Registrare forza esterna, spostamento del corpo rispetto al case, reazioni delle battute e luce plug/linguetta. Applicare prima in asse e poi nelle direzioni oblique più gravose, con il braccio di 15,41 mm e appoggi montati. La rampa deve mostrare l’ingaggio entro l’intervallo previsto per il gioco misurato. Nel confronto assiale calibrato con giochi 0,140 mm, un punto di discriminazione è **0,190 mm a 30 N**, fra circa 0,150 mm per la battuta da 600 N/mm e circa 0,235 mm per quella da 60 N/mm. Con luce sotto 0,25 mm o risposta più cedevole di quella soglia, misurare separatamente il moto PCB–case presso H8105 e la compressione battuta–jack per localizzare l’irrigidimento richiesto. Monitorare J2.14 al microscopio e registrare deformazione o discontinuità elettrica dei giunti prima, durante e dopo lo scarico. Arrestare la rampa alla comparsa di interferenza, cedimento o spostamento permanente. I 30 N sono un punto di prova proposto, subordinato alla verifica del limite del campione e del plug usato per la prova.

## Riproduzione

Prenotazione phoenix-server e lock del lotto verificati sul worktree `hardware`, coincidente con il riferimento locale `origin/hardware` alla prenotazione `3c0ae2912ea7`. Padre Git `10b04a959636`, SHA-256 manifest `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il PCB in copia privata coincide byte per byte con l’adottato. Il replay KiCad 10.0.7 conferma le 121 firme `via_dangling`, 289 aperture sulle stesse 189 reti con gli stessi conteggi per rete, 917 coppie e quattro del selettore USB. Le coppie di estremi scelti dal ratsnest possono variare tra esecuzioni. Sono stati esportati in temporaneo i sei strati richiesti e i due file Excellon. Il confronto d’identità certifica zero chiusure elettriche da questo lotto. [Verifiche native](native.json)

Dalla radice del repository, con Python ≥3.9 e con il rootfs locale KiCad 10.0.7 ARM64 per la seconda verifica:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/mech-j2-case-load-transfer
python3 "$D/study.py" | diff -u "$D/evidence.json" -
bash "$D/native.sh" | diff -u "$D/native.json" -
```
