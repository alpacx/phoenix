# Massa U1.C3–C4 e fanout del byte A

Il ponte F.Cu da 0,50 × 0,20 mm porta C3 al gruppo di massa di C4. Il PCB ricaricato passa da 246 a 245 aperture su 177 reti. La sola fusione tra isole di pad è quella prevista. Passano le 964 coppie pregresse, la coppia nuova, i controlli locali e di banco e le quattro coppie del selettore USB.

DQ8_A e DQ10_A scambiano due PTH che sul padre terminavano il lancio frontale. DQ5_A conserva la sua via. Il confronto per UUID, posizione, tipo e severità conserva tutte le 121 firme. Nel confronto che include anche la rete cambiano esattamente i nomi DQ8_A e DQ10_A sui due avvisi di via pendente. Restano aperti i percorsi fino alla memoria. Il PCB e il selettore usano il progetto, le librerie e le regole del padre.

| Lancio U1 | Lunghezza precedente | Lunghezza attuale | Via GND comune più vicina |
|---|---:|---:|---:|
| DQ5_A | 3,268 mm | 3,346 mm | 1,831 mm |
| DQ8_A | 1,406 mm | 1,407 mm | 1,973 mm |
| DQ10_A | 2,704 mm | 0,854 mm | 2,404 mm |

I file di foratura e i riempimenti In1/In4 coincidono con il padre. Il ponte GND è interamente riferito a In1. Per i tre lanci DDR tutta la superficie fuori riferimento cade nelle aperture delle rispettive vie. Sul rame nuovo il margine minimo nominale rame–rame è 4,652 µm e il margine foro estraneo–pista è 29,230 µm. Il minimo foro–land sulle tre vie è 25,000 µm oltre il requisito. Il percorso finale del byte richiede ancora verifica di skew, SI e qualifica CAM.

[Margini per oggetto](margini.json) · [Differenze DRC per rete e oggetto](drc-delta.json) · [Replay dal padre adottato](../replay-gnd-c3-lanci.sh)
