# VDD-LOGIC-C1613-L401-FCU

**Sospeso per ingombro di J2.** Tre coupon ristabiliscono il ritorno di C1613.2 e collegano C1613.1 a L401.2. Le aperture scendono da 289 a 288 su 189 reti in tutte le pose. Il DRC meccanico esclude tutte e tre le pose. Una chiusura topologica per coupon, zero chiusure ammissibili e zero adottate.

## Prenotazione e base

Il precedente riscontro su `7d973c06658ecc9e533fae161172791ab94596bd` aveva sospeso il CAD perché la riga mancava dal registro operativo. Alla ripresa, il worktree operativo `hardware` e il suo riferimento `origin/hardware` coincidevano a `7338b7356d150d3acc2a960811989d834a6e45d5`. Entrambe le copie riportavano **In lavorazione** per `phoenix-server`. I lock del lotto e delle zone `zona-C1613-sede-posteriore` e `zona-L401-uscita-frontale` concordavano su titolare, worktree, perimetro e padre Git `3830e3d56b9e90a76cfb52eb885e766551efe269`. La prenotazione Git preesistente è `51aae835b4c37d7ee2a033aad62d771d4ad45321`.

Lo SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` coincide con il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) e con il PCB del padre riservato. Il controllo nativo KiCad 10.0.7 sul padre riproduce 121 firme DRC per tipo, severità, UUID e XY e 289 aperture. Le prove usano copie private del checkpoint.

## Delta di prova

Il replay sposta il solo C1613 da B.Cu a F.Cu con pad 1 a nord, rimuove il raccordo posteriore `42e93018-f870-488f-a7b6-9c3fdad2048d` e aggiunge due piste frontali. Il nodo positivo è (68,40; 11,70) mm, la via GND esistente è a (69,20; 14,15) mm. Il taglio preliminare del raccordo posteriore isola C1613.2 e conserva gli altri 588 pad del gruppo alla via originaria (28,95; 32,00) mm. Dopo la ricollocazione tutti i gruppi dei pad preesistenti, esclusi i due pad mobili nel confronto, conservano le proprie connessioni. Sono conservate le due vie GND, il tratto Mac `a683aaed-8833-4014-b8bb-21ad98c3b15c` e tutte le altre primitive preesistenti.

| Posa F.Cu | Centro XY (mm) | C1613.1 lunghezza × larghezza (mm) | C1613.2 lunghezza × larghezza (mm) | Nuove segnalazioni |
|---|---|---|---|---|
| [Nominale](verification-nominale.json) | 68,450 / 13,200 | 0,552 × 0,50 | 0,750 × 0,60 | 1 courtyard, 3 serigrafia |
| [Allineata al nodo](verification-centrata.json) | 68,400 / 13,200 | 0,550 × 0,50 | 0,800 × 0,50 | 1 courtyard, 3 serigrafia |
| [Limite ovest](verification-limite-ovest.json) | 68,325 / 13,200 | 0,555 × 0,50 | 0,875 × 0,50 | 2 courtyard, 3 serigrafia |

J2 occupa da X 68,245 a 89,655 mm per tutta l'altezza della finestra autorizzata. Da X 67,300 a J2 restano 0,945 mm. La minima proiezione orizzontale del courtyard rettangolare di C1613 è 1,950 mm a qualsiasi angolo. Manca quindi almeno 1,005 mm anche al margine ovest. La prova al limite ovest incontra anche il courtyard di L401. Un'inversione o una rotazione nella stessa finestra non recupera lo spazio necessario. Per proseguire serve un nuovo perimetro autorizzato o una soluzione meccanica per J2.

In tutte le pose, dopo refill e ricarica, passano C1613.1–L401.2, C1613.2–via GND e C431.1/C441.1–L401.2. La rimozione in memoria di ciascuna nuova pista conserva la continuità del rispettivo pad in tutte le pose. Il rame preesistente del rail tocca direttamente C1613.1 e l’anello della via GND tocca C1613.2. I due raccordi aggiunti estendono quindi il contatto già ottenuto dalla posa. Il DRC conserva le 121 firme pregresse e rileva zero nuovi corti o violazioni di clearance. Le 917 coppie pregresse e i quattro controlli del selettore passano sulla copia combinata, con 288 aperture. Il confronto USB è rispetto al DRC del coupon corrispondente e le violazioni meccaniche restano bloccanti.

I poligoni di refill In1/In4 sono identici al padre. La proiezione geometrica dei due nuovi tratti ricade interamente sul rame GND di ciascun piano. Il progetto, le regole e lo stack-up sono quelli del padre. Le verifiche coprono il CAD e la geometria del raccordo e del ritorno. Restano aperte la qualifica del disaccoppiamento, la risposta sotto carico e le prove fisiche.

## Riproduzione

Dalla radice del worktree, con Python di KiCad 10.0.7, `kicad-cli` nel PATH e le librerie footprint standard di KiCad disponibili tramite `KICAD10_FOOTPRINT_DIR`:

```sh
D=hardware/phoenix-g1/migration-rk3562/review/vdd-logic-c1613-l401-fcu
fixture=$(bash "$D/prepare.sh")
for pose in nominale centrata limite-ovest; do
  python3 -B "$fixture/replay.py" "$fixture" "$pose"
done
```

Con il runtime Linux ARM64 isolato, montare il fixture privato su `/tmp` nel runtime e passare `/tmp/replay.py /tmp <posa>` al suo Python. Il generatore conserva gli UUID preesistenti e assegna UUID deterministici ai due tratti. Gli SHA dei tre coupon dopo refill coincidono fra le rigenerazioni. I JSON riportano il delta, gli hash e le firme DRC. Il PCB adottato, il registro operativo e i lock sono rimasti intatti.
