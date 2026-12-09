# REPLAY-COMBINATO-3FF623751F874F

Prova CAD privata dei due delta adottabili alla prenotazione `32376842c131f1086babca3465f9c504c61ed064`. Il registro operativo e il riferimento `origin/hardware` coincidono. La riga del lotto e il lock indicano `phoenix-server`, questo feature worktree e il padre `2f1c643a852581ed5f2b369ff1a09c9cc78edb33`. Il checkout punta al commit di prenotazione, che differisce dal padre per la sola riga in BACKLOG. I lock delle due sorgenti e delle tre zone appartengono a `phoenix-server`.

| Delta | Padre prenotato | Consegna | SHA-256 PCB sorgente rigenerato |
|---|---|---|---|
| C1612, banco VDD_LOGIC e ritorno GND su B.Cu | `ab8873555671c71e396678ca0be54854265abeb7` | `a159d9c96c639612fb8f86777fd49d752782762f` | `199549a9a506a952e717b7025d673dddd22868b4908dde1eb58d64e4f5ca4196` |
| R1503, alimentazione +1V1_LPDDR4 su F.Cu | `4e9672078f84a3d769178abd221ef318d94b5b43` | `68c6308aefed9341683eb62c181a7a239864fa1d` | `82505f4579e38383a50bb3c9c818170434ff49ceb6dbcf2e18f1bc4d5768a890` |

Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`. PCB padre SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il manifest, il PCB, il progetto e le regole coincidono nei padri prenotati, nei padri delle consegne e nel checkpoint del lotto.

Il replay applica i delta per UUID in entrambi gli ordini. I record del rame e delle due impronte coincidono con le sorgenti. Il delta C1612 sposta il condensatore, sostituisce un raccordo GND e aggiunge tre segmenti. Il delta R1503 sposta il resistore e aggiunge il raccordo da 0,40 mm. Il confronto dei record protegge le altre piste, le vie, le impronte e i fori.

Dopo refill e ricarica, C1612.1 raggiunge C1610.1 e C1614.1. C1612.2 raggiunge C1614.2 e la via GND esistente. R1503.2 raggiunge L403.2 e R1503.1 resta isolato dal pad 2 e da U1.1D4. La prova d’accesso C1612 verso il carico aggiunge solo l’avviso di estremità aperta atteso. La prova geometrica R1503.1 verso nord-ovest verifica 0,20 mm di distanza minima dal rame estraneo esaminato. Entrambe le prove d’accesso restano fuori dal PCB combinato.

Entrambi gli ordini producono lo stesso PCB, SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Il DRC ricalcolato misura 289 → 287 aperture su 189 reti, con 121 firme conservate per tipo, severità, UUID e XY e zero nuove violazioni sul candidato e sulla copia con selettore USB. Passano le 917 coppie pregresse, i quattro controlli di continuità sui nuovi raccordi e le quattro verifiche USB. Restano identiche le 571 isole dei pad fissi e i poligoni di massa In1/In4. I risultati sono in [evidence.json](evidence.json).

Le chiusure riguardano il candidato CAD. Il collegamento dal banco VDD_LOGIC al carico, la sua alimentazione a monte, la connessione DDR_RZQ verso U1.1D4 e le qualifiche fisiche restano aperti. Il saldo adottato è zero. L’integrazione spetta all’integratore.

## Riproduzione

Dalla radice del worktree, con KiCad 10.0.7 ARM64 e il runtime isolato del progetto.

```sh
bash hardware/phoenix-g1/migration-rk3562/review/replay-combinato-3ff623751f874f/replay.sh
```

Per KiCad nativo impostare `KICAD_NATIVE=1` e, se necessario, `KICAD_PYTHON` e `KICAD_CLI`. Il replay ricava le consegne dalla prenotazione, estrae le risorse Git in `/tmp` e scrive l’evidenza JSON su stdout. Le librerie storiche del selettore vengono risolte nella sola copia privata.
