# MECH-DAUGHTER-FASTENER-TOL

Il caso peggiore di riferimento non garantisce il montaggio. Il primo vincolo è
la registrazione dei due fori rispetto agli assi di serraggio. Due M2 con
gambo massimo assunto di 2,00 mm e fori minimi Ø2,12 mm hanno 0,060 mm di
gioco radiale ciascuno. Un caso ammesso dallo screening genera 0,29983 mm
di differenza di interasse. Due assi fissati alla base possono assorbirne
0,120 mm, con un deficit di 0,17983 mm. Anche due assi indipendenti liberi
nei quattro fori, prima del serraggio, possono assorbirne al massimo
0,240 mm, con un deficit di 0,05983 mm.

## Geometria e fonti

Prenotazione e lock MECH-DAUGHTER-FASTENER-TOL concordano con il worktree e
il padre Git `9018d87985669c9fae623a92174b9fb1587bde16`. Il manifest corrente
e il PCB sorgente sono identificati da SHA-256 nel [risultato](evidence.json).
Il PCB coincide con quello usato per la proposta della figlia. L'audit
opera su copie temporanee, limita le misure locali a x49–87 e y0–8 mm
e riconcilia contorno e due cerchi della figlia con il coupon nativo.
Il coupon ha due cerchi su Edge.Cuts e nessun footprint. I corrispondenti
NPTH Ø2,20 mm sono presenti sulla base. Per la produzione della figlia
occorre specificare se i cerchi saranno forati o fresati e il relativo
riferimento di registrazione. [Proposta e sorgenti CAD](../mech-daughter-proposal/README.md)

Lo screening usa le capacità pubblicate JLCPCB come scenario, con posizione
foro ±0,075 mm per coordinata per ciascuna scheda, difetto diametrale
−0,08 mm, e arretramento locale del bordo CNC fino a 0,20 mm (regular) o
0,10 mm (precision). L'interpretazione conservativa in XY va confermata con
l'officina, insieme alla validità dei valori per questi NPTH e alla relazione
fra bordo e datum. Le condizioni di produzione e le tolleranze di viti,
distanziali, case e posa dei connettori restano da specificare.
[JLCPCB, Dimension Tolerance e Drilling](https://jlcpcb.com/capabilities/Capab)
· [Guida NPTH JLCPCB](https://jlcpcb.com/blog/npth-design-guide)

Il DF40 ha autoallineamento d'invito dichiarato di ±0,33 mm in singola
direzione XY. Il serraggio usa come criterio geometrico neutro la
coincidenza dei datum effettivi dei due connettori. Le tolleranze
documentate ±0,20 mm sul corpo plug in XY e ±0,15 mm in Z sono quote
dimensionali. Hirose richiede di evitare sollecitazioni dirette al
connettore nel fissaggio delle schede. L'eventuale gioco senza precarico
della coppia accoppiata rimane una quota da qualificare.
[Catalogo DF40, p. 3](https://static.chipdip.ru/lib/824/DOC057824628.pdf#page=3)
· [Linee guida Hirose, §1.1.7](https://www.hirose.com/en/product/document?clcode=CL0684-4006-1-51&documentid=0001442210&documenttype=Guideline&lang=en&productname=DF40C-24DS-0.4V%2851%29&series=DF40#page=6)
· [Inviluppi Phoenix](../mech-connector-envelopes/README.md)

## Pose, giochi e limiti

Per un punto relativo al datum J3, lo spostamento rigido è
`t + (Rθ − I)p`. Con `|t| ≤ T` e `|θ| ≤ Θ`, il massimo è
`T + 2|p|sin(Θ/2)`. Per assi solidali alla base si sottrae inoltre
`2√2·0,075 = 0,21213 mm` dal gioco radiale per foro, dagli errori di
posizione indipendenti delle due schede. Il budget per posa a partire da
J3 è `T + 2|p|sin(Θ/2) + e ≤ (Dmin − dmax)/2`, con `e` che comprende
anche le registrazioni aggiuntive effettive di assi e connettori se non
già conteggiate. Si confrontano simultaneamente entrambi i fori e J3.

| Ipotesi | H8101, residuo radiale | H8102, residuo radiale | J3 |
|---|---:|---:|---|
| Nominale e centrato | +0,100 mm | +0,100 mm | 40 centri nominali registrati |
| J3 centrato, diametri minimi e posizione foro sfavorevole | −0,152 mm | −0,152 mm | 0 mm di errore di posa, assumendo registrazione esatta |
| Come sopra con T = 0,025 mm e Θ = 0,100° (sensibilità) | −0,203 mm | −0,204 mm | −0,032 mm sul criterio geometrico neutro, prima della posa dei connettori |

I pad 1, 2, 39 e 40 limitano lo screening geometrico ai centri.
Nel caso combinato richiedono 0,03204 mm di budget radiale prima degli
errori di collocazione, con un margine di invito conservativo di
0,29796 mm se si applica 0,33 mm come limite di proiezione. Il margine
d'invito riguarda l'approccio. L'accoppiamento simultaneo agli angoli
provati e il gioco a connettore innestato richiedono conferma.

- **Centraggio sui fissaggi.** Con entrambi i fori della base a +0,075 mm
  in X e quelli della figlia a −0,075 mm, gli interassi coincidono. Il
  centraggio perfetto dei due fissaggi porta J3 fuori registro di
  0,150 mm anche a rotazione zero. A J3 neutro i due fissaggi fissi
  hanno ciascuno −0,090 mm. Questo è distinto dal caso di interasse
  incompatibile.
- **Interasse incompatibile.** Si allarga la base di 0,150 mm in X
  (ogni foro va verso l'esterno di 0,075 mm) e si stringe la figlia di
  0,150 mm in X. La differenza fra `hypot(30,15; 1)` e
  `hypot(29,85; 1)` è 0,29983 mm. Per la disuguaglianza triangolare
  nessuna combinazione di traslazione e rotazione può recuperare il
  deficit. Annullarlo in questo solo caso richiede Ø2,380 mm nominali
  con assi fissi o Ø2,230 mm su tutti e quattro i fori con assi liberi
  e la stessa tolleranza diametrale.
- **Limite robusto con J3 centrato.** Per garantire entrambi i fori
  con assi fissi e gli errori foro dello screening servirebbe almeno
  Ø2,505 mm nominale, prima di ogni ulteriore tolleranza. Mantenendo
  Ø2,20 mm, alle due schede spetterebbero al massimo ±0,0212 mm per
  coordinata ciascuna se dividono il budget in parti uguali e gli altri
  errori sono nulli. Il caso combinato richiede almeno Ø2,606/2,609 mm
  rispettivamente, oppure la relativa riduzione delle tolleranze.

## Appoggio della testa o rondella

Il limite dell'OD circolare interamente dentro la sagoma della figlia
è due volte la distanza minima dal centro effettivo al bordo, ridotta
dall'arretramento del bordo e dall'eventuale eccentricità della rondella.
Il bordo nord è il limite di entrambi i fissaggi. Per l'asse riferito alla
base, a posa nominale la traslazione del centro verso quel bordo è al più
0,075 mm. Nel caso combinato si usa il limite radiale
`√2·0,075 + T + 2|p|sin(Θ/2)` per coprire tutte le direzioni.

| OD massimo entro la sagoma della figlia | H8101 | H8102 |
|---|---:|---:|
| Nominale | 8,000 mm | 6,000 mm |
| Posa nominale, CNC regular | 7,450 mm | 5,450 mm |
| Posa nominale, CNC precision | 7,650 mm | 5,650 mm |
| Caso combinato, CNC regular | 7,287 mm | 5,284 mm |
| Caso combinato, CNC precision | 7,487 mm | 5,484 mm |

Per la riserva Ø5,40 mm il caso combinato lascia 0,142 mm a H8102
per arretramento del bordo, eccentricità e sovradimensionamento
radiale cumulati. Il CNC regular eccede il budget di 0,058 mm.
Il CNC precision lascia 0,042 mm disponibili per gli altri contributi.
Per l'appoggio anulare attorno al foro, il raggio esterno deve anche
superare il raggio massimo del foro più il disassamento effettivo.
Per una rondella che debba lasciare completamente libero il foro, la
stessa condizione vale per il raggio interno. Larghezza minima dell'anello
di contatto, distribuzione del carico e planarità richiedono quote
dell'hardware.

Le scatole dei courtyard, proiettate per lato e considerate conservative,
danno un secondo limite se una testa o un distanziale occupa lo stesso
piano dei componenti della base. Con il solo errore del centro
`√2·0,075 mm`, i massimi F/B sono Ø5,759/5,554 mm per H8101
(C468/C445) e Ø5,328/6,143 mm per H8102 (R431/C8103).
La riserva Ø5,40 mm sul fronte di H8102 eccede quel limite di diametro
di 0,072 mm prima delle tolleranze di posa del componente. Il
courtyard frontale proprio di ciascun foro ha Ø4,90 mm.
Il coupon non definisce courtyard o land del socket. L'effetto
tridimensionale delle proiezioni dipende dalle quote Z e dalla sede
effettiva della testa, rondella o distanziale. Per esempio, con i
3,50 mm nominali fra le schede, l'intervallo in altezza dei distanziali
deve rientrare nella finestra di accoppiamento qualificata, assorbire
il dislivello delle due sedi senza flettere la figlia e lasciare libero
il volume fra le schede. Il presente bilancio non contiene una misura di
serraggio o continuità del connettore fisico.

## Riproduzione

Dalla radice del repository, con Python 3 e libreria standard:

```sh
r=hardware/phoenix-g1/migration-rk3562/review/mech-daughter-fastener-tol
python3 "$r/audit.py" | diff -u "$r/evidence.json" -
```

La prova inventaria le 40 piazzole di J3, i due NPTH e i courtyard
F/B nel corridoio. Il controllo nominale dà margine per i fissaggi e
coincidenza geometrica di J3. Il controesempio chiude la verifica
di garanzia nel caso peggiore e identifica il limite da correggere.
