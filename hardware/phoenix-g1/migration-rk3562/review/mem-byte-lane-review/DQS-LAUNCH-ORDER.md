# Riordino congiunto DQ5/DQ6 e DQS0_B lato U2

Il riordino locale a quattro vie non libera il collo fra DQ5 e DQ6 nelle geometrie provate. Conservando per ogni ostacolo il margine già presente, 88 configurazioni hanno quattro fanout F.Cu compatibili fra loro. La massima apertura alla sezione In3 rimane **0,250 mm** tra mezzerie, contro **0,400 mm** richiesti. Alcuni ripiazzamenti dei soli DQ aprono il varco, ma invadono le uscite DQS sul fronte.

L'analisi usa PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Verifica i quattro fanout simultaneamente, con entrambe le vecchie piste DQS libere di cambiare geometria. Le sfere, il rail +1V1_LPDDR4, GND, DQ4, CS0N, CKE0, CK e gli altri oggetti rimangono fissi. [Sezioni dello studio precedente](DQS-ALTERNATE-GATES.md) · [Dati e UUID](dqs-launch-order.json)

| Rete | Sfera U2 e centro (mm) | Via di partenza (mm) | UUID |
| --- | --- | --- | --- |
| DQ5_B | V4 · (28,000, 13,225) | (28,400, 12,900) | `8965c486-2c6a-4514-8720-8f056b39cb2e` |
| DQ6_B | Y4 · (28,000, 14,525) | (28,400, 14,200) | `ebd15138-8aec-41d1-b09e-d1e5ce876f36` |
| DQS0N_B | V3 · (27,200, 13,225) | (27,600, 12,900) | `67e527b1-c50d-47ff-b694-44bf1ba8765a` |
| DQS0P_B | W3 · (27,200, 13,875) | (27,600, 13,550) | `1b7af2fc-d411-4570-bd5e-70e92f48df68` |

## Soglia geometrica

La sezione è x = 28,400 mm e y = 12,950–14,150 mm. Con via da 0,450/0,200 mm e pista da 0,200 mm, il raggio d'esclusione per la mezzeria è 0,525 mm per il rame e 0,450 mm per il foro. DQ5 e DQ6 distano 1,300 mm fra i centri e lasciano libero y = 13,425–13,675 mm. Due piste in parallelo con gap fra bordi di 0,200 mm richiedono 0,400 mm fra mezzerie.

- Con le vie nella colonna x = 28,400 mm, allargare la sezione richiede **0,150 mm** in più fra centri DQ5/DQ6 lungo Y.
- Con Y fissa e spostamento solo lungo X, una sola via deve arretrare di almeno **0,367423 mm** dalla sezione. Con arretramento X uguale per entrambe, servono **0,270416 mm** per via. Questi sono limiti geometrici per l'ombra circolare delle due vie sulla sezione, prima del controllo degli altri oggetti e del raccordo F.Cu.

## Risultati del riordino

Per ciascuna via si esplora una griglia da 0,025 mm su ±1,500 mm per asse e distanza dalla propria sfera fra 0,300 e 2,400 mm. Ogni raccordo conserva 0,100 mm su F.Cu e viene verificato come retta, come due segmenti assiale/diagonale oppure come percorso a più svolte lungo fino a 3,200 mm. Il calcolo riprende la geometria di piste, via, fori e pad dal PCB, senza le quattro vecchie vie e i loro raccordi fra gli ostacoli. Le polilinee DQS dei tentativi precedenti non sono vincoli della nuova ricerca.

Il primo profilo applica i margini di nuova geometria di 0,200 mm verso rame estraneo, 0,250 mm verso fori e fra fori, 0,0762 mm fra rame dei segnali DDR su F.Cu e 0,100 mm verso le sfere DDR. Il secondo permette di ripetere una distanza preesistente inferiore solo per lo stesso oggetto e la stessa coppia di geometrie. Le nuove coppie di fanout rispettano il margine pieno anche in questo secondo profilo.

| Rete | Siti esaminati per profilo | Primo profilo · siti con raccordo | Margine esistente preservato · siti con raccordo |
| --- | ---: | ---: | ---: |
| DQ5_B | 14.096 | 36 | 45 |
| DQ6_B | 14.096 | 0 | 1 |
| DQS0N_B | 14.096 | 34 | 49 |
| DQS0P_B | 14.097 | 0 | 2 |

Nel primo profilo mancano due fanout individuali. Nel secondo DQ6 ha soltanto la posizione originale. I due siti DQS0P sono (27,600, 13,550) e (27,600, 13,525). Le scelte per DQ5 e DQS0N permettono variazioni di ordine vicino a Y = 12,900 mm. Fra le 88 configurazioni con quattro raccordi compatibili, DQ5 precede N in 12, condivide la sua coordinata Y in 10 e lo segue in 66. DQS0P e DQ6 restano a Y maggiore in ogni configurazione. Nessuna aumenta la luce oltre la sezione di partenza.

| Configurazione di confronto | DQ5 (mm) | DQ6 (mm) | Luce delle sole vie DQ |
| --- | --- | --- | ---: |
| Migliore compatibile con tutti e quattro i fanout | (28,400, 12,900) | (28,400, 14,200) | 0,250 mm |
| Migliore apertura con i soli DQ compatibili | (27,775, 13,025) | (28,400, 14,200) | 0,725 mm |
| Minori conflitti residui fra le configurazioni che aprono almeno 0,400 mm | (27,700, 13,150) | (28,400, 14,200) | 0,725 mm |

Il profilo a margine preesistente trova **399 coppie di raccordi DQ5/DQ6** reciprocamente compatibili, di cui **300** con luce da 0,400 mm o più fra le ombre dei soli DQ. Nessuna di queste ammette contemporaneamente i fanout DQS0N e DQS0P. Il caso con minori conflitti mantiene N a (27,600, 12,900) e P a (27,600, 13,550). DQ5 si trova a 0,269258 mm dalla via N e a 0,412311 mm dalla via P, contro 0,575 mm richiesti dal margine rame–foro. La distanza centro via–mezzeria del raccordo opposto è 0,269258 mm nelle due verifiche DQ5/N, contro 0,400 mm. Il modello registra questi quattro riscontri, con i segmenti esatti nel JSON.

Due ostacoli fissi spiegano la ridotta libertà residua. Il possibile spostamento di DQS0N a (27,575, 12,900) riduce la distanza al pad +1V1 a (27,200, 12,575), UUID `39cce7ea-2746-4a93-9dbb-cc9a9cbb52c1`, da 0,515388 a 0,496236 mm. Il sito DQ6 a (27,600, 13,550) quando DQS0P è liberata supera il controllo del barilotto nel profilo a margine preesistente, ma il raccordo diretto attraversa i margini di DM0_B `42b6e615-4079-404d-96a8-e6e6508437d0`, del pad GND `49ad16bc-45fe-499e-ac35-fba1dec5d4ac` e del relativo rame frontale `c5fb96d0-30e5-4e47-9826-b8cc5aa0e385`. La ricerca a più svolte non raggiunge quel barilotto dalla sfera Y4.

Qui l'apertura misurata è un limite favorevole, calcolato dalle sole vie DQ5/DQ6. Un sito che supera 0,400 mm deve poi superare l'interazione frontale dei quattro fanout e il raccordo di entrambe le polarità al varco su In3. La seconda fase non ha ricevuto layout frontali compatibili con quella luce. I pad B.Cu, gli antipad e il riempimento finale restano verifiche di un futuro layout. Il risultato delimita questa finestra e la geometria di via attuale, con rail e GND fissi.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dqs_launch_order.py" > "$scratch"
cmp "$scratch" "$d/dqs-launch-order.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
