SOSPESO  
U2.K3–L403.2 è l’unica nuova chiusura verificata. G3 e J3 sono ripristinati. F3 resta sospeso per il margine foro–pad. Zero chiusure adottate.

| Copia privata | Aperture |
|---|---:|
| Padre adottato | 287 |
| F3 isolato, senza via U3 | 286 |
| K3 isolato | 286 |
| F3 nuovo + K3, senza via U3 | 285 |
| Copia del combinato CAM storico F3/U3 + K3 | 284 |

**F3.** Con 25 µm di scostamento sfavorevole, il foro Excellon lascia **249,696 µm** verso U2.G3, con un deficit di **0,304 µm** sul minimo richiesto. La variante che recupera margine su G3 lascia soltanto 229,232 µm tra il foro DQS e U2.E4. [Misure F3](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-memory/hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin/evidence/precision.json>)

**K3.** Nello stesso scenario restano **396,841 µm** verso K4, **300,500 µm** verso i piani GND e **100 µm** di anello. I ritorni G3 e J3 raggiungono U4.69. [Verifica K3](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-memory/hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin/evidence/k3-registered-verification.json>)

I due replay hanno riprodotto **24 varianti byte per byte**. Le quattro schede consegnate conservano dopo refill e reload tutte le **121 firme DRC** del padre, le 921 coppie pregresse, le otto connessioni di interfaccia e i quattro controlli USB. Tutti i 13 gruppi sono classificati nel rapporto. Tempo CAD trascorso **0,771 ore**. Il PCB condiviso e il combinato in revisione CAM sono rimasti intatti. La consegna è locale, senza commit o push. [Rapporto e quattro schede](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-memory/hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin/README.md>) · [Replay A/B](</home/francesco/.local/state/phoenix-queue/jobs/feature/section-memory/hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin/replay-check.json>)