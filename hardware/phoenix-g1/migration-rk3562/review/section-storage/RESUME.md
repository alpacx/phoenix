# Ripresa SECTION-STORAGE

Registro operativo e `origin/hardware` coincidono a `4b4879bca0476e640078cddf91b96c519cb952d3`. La riga STORAGE è in lavorazione per `phoenix-server` su `feature/section-storage`, con padre `0c3262e89f03c7a06e5e65ed87339e4f61a7fd26`, come i lock `SECTION-STORAGE` e `zona-sezione-STORAGE`. SHA-256 manifest `808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277`; PCB padre `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il manifest corrente e quello della prenotazione coincidono. Le prove sono circoscritte al piazzamento di C8001 su B.Cu e al suo raccordo di massa, con l'altro estremo del raccordo fisso. I riferimenti alle riserve e le cause per tutte le 19 aperture si trovano nell'[inventario del lotto](README.md#classificazione-completa).

La ripresa verifica ipotesi distinte sul lato condensatore. La rotazione cambia la direzione di uscita del positivo e richiede di ripristinare insieme il ritorno C8001.2. L'uscita U8001.C2 resta il vincolo indipendente: il test precedente dimostra il collo fra quattro land a passo 0,50 mm sul retro e la distanza rame di 0,150 mm di una via centrata rispetto a 0,200 mm richiesti. Le nuove pose mantengono land, vie, regole e stack. Per C6/E7 e per i lanci U1 restano aperte le richieste di coordinamento. Il DRC fresco conferma gli stessi 19 collegamenti aperti della sezione e 287 globali su 189 reti.

## Esiti dopo refill e reload

| Ipotesi C8001 | Centro in mm | Angolo KiCad | Nuove firme DRC | Esito |
| --- | --- | ---: | ---: | --- |
| Uscita a nord | (30,10; 13,15) | 90° | 4 | Distanze da due tratti GND e da una via GND. |
| Uscita a sud | (30,10; 13,85) | 270° | 7 | Corto verso la via GND e sovrapposizioni di courtyard con C1674 e TP9. |
| Inversione verso ovest | (29,80; 13,55) | 0° | 5 | Corti verso il raccordo GND riposato e un tratto GND fisso. |
| Raccordo traslato a est con inversione | (30,30; 13,50) | 0° | 7 | Corti verso i tratti GND e una via GND. |
| Raccordo traslato a sud | (30,40; 13,65) | 180° | 1 | Sovrapposizione con C1674, anche nel coupon USB. |
| Raccordo arretrato dal courtyard di C1674 | (30,425; 13,575) | 180° | 0 | Verificato con e senza selettore USB. |

Il combinato selezionato conserva le 121 firme DRC per UUID e XY, i poligoni GND In1/In4 del rispettivo padre, le 921 coppie pregresse e le quattro coppie del selettore USB. Restano continui RESET_N fra U8001.K5 e R8003.2, i sette raccordi VCC da U8001.E6, il gruppo C8003.1–M4/N4/P3/P5 e gli otto ritorni di C8001.2 verso U8001. La riposa lascia invariato il collo di uscita VDDI. Saldo STORAGE **0 chiusure su copia e 0 adottate**, con tutte le 19 aperture ancora classificate nel rapporto del lotto.

Le coordinate prima e dopo, gli UUID, le firme e gli hash sono in [resume-evidence.json](resume-evidence.json). Dalla root, `bash hardware/phoenix-g1/migration-rk3562/review/section-storage/replay.sh` ricostruisce anche i coupon respinti e il combinato. Per un ambiente KiCad montato esternamente, impostare `CAD_SCRATCH` su una directory privata vuota, `CAD_MOUNT` sul suo percorso interno e `KICAD_CLI` e `KICAD_PYTHON` sui wrapper. Le prove sono geometriche e topologiche. La qualifica elettrica, CAM e fisica resta aperta.

## SECTION-MEMORY · evidenza distinta

La riga corrente indica **Sospeso** e rimanda alla consegna `eda94c19589648c39ef9d42df59e2fc9bce5ac43`. Il primo replay della riapertura, già salvato in quella consegna, isolava U2.F3 senza via U3 in una directory privata nuova. Verificata la corrispondenza SHA-256 del PCB F3 archiviato con quello del replay preesistente, `2376c702da0a756e5c397ba2f0ccbd1a75678740cee61992eadf53dc48379387`. F3 verso L403.2 porta le aperture da 287 a 286 in copia. Sul pad estraneo U2.G3 il minimo nominale foro–pad è 265,389 µm, con 15,389 µm sopra il minimo CAD di 250 µm. Il combinato già revisionato F3 + U3 resta a 285 aperture in copia, con 3,892 µm nominali di margine per U3. Entrambe le prove restano in attesa di conferma CAM con zero adozioni. Risultati consultabili con:

```sh
git show eda94c1:hardware/phoenix-g1/migration-rk3562/review/section-memory-f3/README.md
git show 2a64f5d:hardware/phoenix-g1/migration-rk3562/review/section-memory/README.md
```
