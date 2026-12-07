# U2.B5–D5, alimentazione LPDDR4

Padre eth-cfg-ext-lcsc, SHA-256 8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255. Due prove private F.Cu, pista 0,35 mm, senza spostare oggetti o introdurre fori. Entrambe respinte.

| Percorso | Aperti nel DRC | Esito locale |
|---|---:|---|
| Padre adottato | 289 | 189 reti aperte |
| Ovest (x 28,33 mm) | 288 | 4 corti con DQ7_A/DQ6_A, una violazione foro e una distanza da U2.C4 di 0,0509 mm rispetto a 0,0762 mm richiesti |
| Est (x 29,27 mm) | 288 | Corto e incrocio con il ritorno GND di C5, 6 violazioni di distanza e 2 di distanza foro |

Le copie ricaricate non superano la verifica; il calo del conteggio DRC da solo non attesta il collegamento. Il DRC nelle copie temporanee riporta anche 199 avvisi di libreria footprint: il percorso relativo della libreria non è stato replicato. Le violazioni rame elencate sopra coinvolgono direttamente le piste aggiunte. Nessuna integrazione proposta, zero chiusure adottate. Nessuna misura fisica.

Riproduzione: eseguire trials.py con Python KiCad passando la directory del PCB padre e una directory di uscita. Eseguire kicad-cli pcb drc --format json su ciascun PCB. Per riprendere: coordinare lo spostamento delle vie DQ6/DQ7 con il titolare del fanout DDR, oppure verificare una transizione su strato interno insieme al ritorno GND. Le prove escludono solo le due geometrie specificate.
