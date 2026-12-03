# Finestra meccanica e registrazione del coupon DS1

Il banco di saldatura entra sul retro di eth-cfg-ext con centro **(23,75, 35,25) mm**. Una coda che aggira il bordo sud e rientra direttamente sul fronte incontra componenti. La posa resta adatta a una prova su coupon con pannello sostenuto da una dima separata. Il disegno Wisevision rev. B e le tolleranze dei tredici contatti consentono di dimensionare la dima iniziale, mentre i margini di saldatura vanno misurati sul campione. [Disegno Wisevision, p. 5 e § 8](../../reference/display-C2890616.pdf) · [Coupon rilevato in KiCad](../experiments/display-component-review-parallel/direct-flex-land-review.json)

## Registrazione dei tredici contatti

Il coupon ha land rettangolari da 0,40 × 2,20 mm a passo 0,70 mm, con luce nominale 0,30 mm tra land. Il disegno del flex dà passo locale 0,70 ± 0,04 mm, distanza fra i centri dei contatti estremi 8,40 ± 0,10 mm, larghezza dei contatti 0,35 ± 0,04 mm, coda 12,40 ± 0,20 mm e spessore 0,13 ± 0,03 mm. La dima usa i **centri dei contatti 1 e 13** come riferimenti ottici. Il bordo della coda da solo non definisce con sufficiente precisione il centro della fila.

Per il contatto `k` da 1 a 13, ponendo `i=k-1`, la deviazione massima `d` dopo il centraggio sui due estremi è `min(0,24; 0,05 + 0,04 × min(i,12−i)) mm`. Il calcolo massimizza lo scarto fra l’errore cumulato a sinistra e a destra, imponendo ±0,04 mm per intervallo e ±0,10 mm sulla somma. Include disuniformità di passo, che la misura dei soli estremi non rileva. Il caso con errore distribuito linearmente sarebbe più favorevole, con uno scarto massimo di 50 µm agli estremi.

La tabella aggiunge al caso peggiore 30 µm di errore laterale della dima. Questo budget iniziale può essere ripartito in ±20 µm di traslazione e fino a circa 10 µm per rotazione di 0,5° su una profondità di 1,15 mm, riferita all’asse di centraggio. La rotazione sposta inoltre i contatti estremi lungo Y di circa 37 µm. Sovrapposizione minima `(0,40 + 0,31)/2 − d − 0,03` e distanza minima dal rame del vicino `0,70 − (0,40 + 0,39)/2 − d − 0,03`. Entrambe sono proiezioni nominali. Restano da sottrarre errore del PCB, deformazioni, tolleranza del rilevamento ottico e flusso di lega.

| Pin fisici | Deviazione flex massima | Sovrapposizione minima | Distanza minima al land adiacente |
|---|---:|---:|---:|
| 1, 13 | 50 µm | 275 µm | 225 µm |
| 2, 12 | 90 µm | 235 µm | 185 µm |
| 3, 11 | 130 µm | 195 µm | 145 µm |
| 4, 10 | 170 µm | 155 µm | 105 µm |
| 5, 9 | 210 µm | 115 µm | 65 µm |
| 6, 7, 8 | 240 µm | 85 µm | 35 µm |

Questa è una verifica di sovrapposizione e separazione, con nessuna soglia di accettazione del giunto implicita. A centraggio perfetto, un dito da 0,39 mm lascia appena 5 µm per lato per contenimento completo nel land da 0,40 mm. La fattibilità dipende dal riscontro ottico di tutti i tredici contatti, compresi gli NC, e dal processo. Longitudinalmente le due viste Wisevision danno lunghezze esposte 1,70–2,30 e 1,40–2,00 mm. La quota massima di 2,30 mm può superare il land da 2,20 mm. La differenza fra lunghezze nominali non garantisce visibilità della lega. La dima deve fissare lato di contatto, pin 1 e riferimento longitudinale dopo aver identificato la vista applicabile alla posa. [Guida AMADA, pp. 2 e 8](https://amadaweldtech.com/wp-content/uploads/2023/04/Whitepaper-Part-Design-Guidelines-for-Reflow-Soldering-Flex-to-PCBs.pdf)

## Finestra e interferenze sul PCB

Verifica in sola lettura con pcbnew 10.0.7 sul [checkpoint eth-cfg-ext](../experiments/phy-power-parallel/layout-eth-cfg-ext.json), SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Coordinate dal contorno nominale 90 × 40 mm, con bordo sud Y = 40,00 mm. Le finestre sono proiezioni XY, senza stack meccanico in Z, rilievo saldature, riempimenti, case e pannello.

| Finestra | Limiti XY in mm | Risultato in pianta |
|---|---|---|
| Banco più margine di lavoro ipotizzato di 0,25 mm per lato | X 19,100–28,400, Y 33,900–36,600 | Nessuna intersezione con courtyard posteriori, riserve meccaniche e piste/vie B.Cu. Distanza minima fra rettangoli di ingombro 1,223 mm da C1301. Bordo del rame del coupon a 3,650 mm dal bordo sud. |
| Coda massima più 0,25 mm per lato, sul retro | X 17,200–30,300, Y 33,900–40,000 | Nessuna intersezione poligonale con courtyard posteriori e riserve. La proiezione contiene sette vie, fra cui GND, +5V_MAIN e +3V3_SYS. Serve un ponte isolante/sollevato o una dima fuori scheda per evitare pressione sui barili e contatto con rame esposto. |
| Fascia di ritenzione ipotizzata da 1,50 mm | X 17,200–30,300, Y 36,850–38,350 | Rimangono almeno 0,50 mm dal land e 1,65 mm dal bordo sud. Nessuna interferenza di courtyard posteriore, ma tre vie attraversano la fascia: GND a (21,45; 38,25) e (24,13; 37,50), +3V3_SYS a (18,55; 36,65) con diametro 0,80 mm. La fascia non consente una pressa a contatto diretto con il PCB. |
| Uscita a piena larghezza e rientro di 2,50 mm sul fronte | X 17,200–30,300, Y 37,500–40,000 | Interferisce con C1304, C1305 e C1501. Il percorso frontale richiede spazio verticale sopra i corpi oppure una sagoma o posizione diversa. |

La scansione ha campionato X = 7,00–70,00 mm e Y = 33,25–36,50 mm a passo 0,25 mm (**3.542 pose**) e richiesto contemporaneamente banco libero da rame posteriore, coda libera da courtyard e riserve su B, rientro libero da courtyard e riserve su F. Nessuna posa passa tutti i filtri. La scansione riguarda coda ortogonale sul solo bordo sud con larghezza 13,10 mm e rientro planare. Un percorso tridimensionale con distanziali, un altro bordo o un pannello sostenuto fuori contorno sono configurazioni da verificare separatamente. La posa storica (12,50; 37,00) ha un banco libero ma il corridoio largo attraversa TP5 sul retro e quattro courtyard sul fronte.

La lunghezza dal bordo del modulo alla punta del flex è 15,88 ± 0,50 mm nel disegno disteso. Il pannello misura 27,95 ± 0,15 × 13,50 ± 0,15 × 1,50 ± 0,10 mm e l’area attiva 21,70 × 10,80 mm. Per il case serve una sezione riferita alle quote dell’area attiva, non un’apertura centrata per ipotesi sul corpo. Il raggio minimo di piega e il profilo termico specifico del flex non sono indicati. Lo spessore nominale del PCB è 1,60 mm e la posa del coupon da sola non definisce la traiettoria o il raggio. I fissaggi M2 esistenti sono lontani dal banco. Il più vicino in pianta, H8104 a (20,25; 9,00), dista circa 26,48 mm dal centro. Per la prova di ritenzione usare un supporto solidale al case o alla dima esterna.

## Prossimo esperimento

Usare la posa (23,75; 35,25) con coupon separato e dima di misura. La guardia iniziale del banco è 9,30 × 2,70 mm e la larghezza utile minima della guida libera è 13,10 mm. Prevedere un supporto indipendente del corpo e un trattenimento sul rivestimento della coda, a valle dei land, con battuta che impedisca di caricare il vetro o il giunto. Un inserto isolante e sollevato può simulare la fascia di ritenzione senza appoggiare sulle vie. Provare una sezione fuori scheda per la piega finché il produttore o il fornitore del processo non dà il raggio utilizzabile e le quote in Z. Prima del fissaggio permanente, misurare su almeno un campione tutti i centri e bordi di rame, il lato esposto e la relazione fra corpo e coda. Verificare che un lato di termode e una vista di ispezione restino accessibili con la dima montata.

Dopo conferma del tipo di terminazione, definire profilo e quantità di lega su provini, poi documentare allineamento e ispezionare ponti, continuità, tenuta e stabilità del contatto durante flessione e cicli termici. Il passaggio da coupon a PCB e case richiede la sezione meccanica e la validazione di processo. [Ricerca della controparte e guida al processo](ds1-ricerca-controparte-fpc.md)
