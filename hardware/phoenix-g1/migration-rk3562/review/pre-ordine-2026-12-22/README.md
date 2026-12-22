# Phoenix G1 · Verifiche prima dell’ordine del 22 dicembre 2026

Il riferimento adottato resta [hdi-sonda1891](../board-continuity/hdi-sonda1891/phy-joint.kicad_pcb), commit `3ca0956f`. Gli studi qui raccolti sono separati dal PCB e dalla distinta di produzione.

## Case AL01

[Modello STEP](case-AL01/Phoenix-AL01.step) · [Due tavole A3](case-AL01/Phoenix-AL01.pdf) · [Quote del PCB](case-AL01/datums.json) · [Verifiche geometriche](case-AL01/checks.json) · [Ingombri dei dissipatori](case-AL01/kit-check.json)

Per il solo preventivo di lamiera, il modello contiene un coperchio a U e una piastra piana in alluminio 5052 da 1 mm. L’ingombro metallico è 90 × 45 × 23 mm. Due testate ipotizzate in polimero da 2,5 mm porterebbero la lunghezza a 95 mm. Testate, passaggi per USB-C, RJ45 e antenna, fissaggi ed elettronica sono esclusi dallo STEP. Riferimenti JLCCNC per [piegatura](https://jlccnc.com/help/article/sheet-metal-fabrication-guidelines) e [formati](https://jlccnc.com/help/article/sheet-metal-fabrication-file-requirements).

Controllo su SE-01 con i tre ricambi candidati. Le coordinate principali coincidono con la base. Il modello considera dissipatori centrati, adesivo da 0,20 mm e nessun ponte termico verso il coperchio.

| Componente | Base e altezza, mm | Esito geometrico nominale |
|---|---|---|
| U1 · RK3562 | 14 × 14 × 6 | 8,25 mm fino al coperchio. Verificare il centraggio vicino a Y2001. |
| U2 · LPDDR4 | 8,8 × 8,8 × 5 | 7,15 mm sotto il display ipotizzato e 1,60 mm tra i due dissipatori. |
| U5 · Ethernet | 8,8 × 8,8 × 5 | La proiezione interseca dieci aree di rispetto dei componenti vicini. |
| U25 · Wi-Fi | 8,8 × 8,8 × 5 | Mancano 2,85 mm verso la piastra inferiore. |

Confermare le quote di display, comando, flessibile, antenna e connettori, la tolleranza di montaggio e l’eventuale espansione. Il confronto usa gli ingombri selezionati e le aree di rispetto KiCad. Restano da misurare temperatura e prestazioni radio a case chiuso.

## Componenti

[Disponibilità e fabbisogno](../jlc-disponibilita-2026-12-22.md) · [Alternative per U6, R1201 e Y2002](alternative/README.md). I CSV di prova sono per una sola scheda. Restano esclusi DS1 e cinque passivi da qualificare.

## Variante SE-01

[Pacchetto di revisione KiCad](SE-01/Phoenix-SE-01.zip) · [Posizione](SE-01/posizione.png) · [Schema](SE-01/SE-01.pdf) · [BOM incrementale](SE-01/BOM-delta.csv) · [CPL incrementale](SE-01/CPL-delta.csv)

Il pacchetto contiene la copia candidata, i controlli, le istruzioni di riproduzione e il manifesto SHA-256. Dopo l’estrazione, da Phoenix-SE-01 eseguire `shasum -a 256 -c SHA256SUMS`. La decisione sull’accesso al bus I²C tramite J3 rimane aperta nel [piano di lavoro](../../PIANO-DI-LAVORO.md). Nessuna attivazione del dispositivo o programmazione di chiavi.
