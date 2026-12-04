# DFM · riconciliazione delle posizioni SMD LCSC

**358 posizioni SMD riconciliate su 378 footprint.** KiCad 10.0.7 esporta 182 posizioni top e 176 bottom. Riferimento, valore, package, faccia, XY e angolo coincidono col PCB per ogni riga alla precisione del CSV. L'audit copre tutta la scheda, comprese le esclusioni. [CSV KiCad per verifica](smd.csv) · [Inventario per riferimento](reconciliation.tsv) · [Esiti, opzioni e SHA-256](verification.json)

| Export KiCad | Top | Bottom | Totale | Esclusioni specifiche |
| --- | ---: | ---: | ---: | --- |
| CSV senza filtri aggiuntivi | 183 | 176 | 359 | 19 footprint con esclusione esplicita |
| `--smd-only` | 182 | 176 | 358 | Anche J2, classificato THT |
| `--smd-only --exclude-dnp` | 182 | 176 | 358 | Nessun footprint con DNP |
| `--smd-only --exclude-fp-th` | 180 | 176 | 356 | Anche J1 e U4, entrambi SMD con pad PTH |

I 19 esclusi esplicitamente sono i 14 punti di test TP1–TP14 e i cinque fori di montaggio H8101–H8105. J1 ha 24 pad SMD e quattro asole metallizzate per lo schermo. U4 ha 69 pad SMD e nove pad PTH Ø 0,30 mm, tutti con numero 69 su GND nell'area termica. Il filtro dei pad PTH toglierebbe quindi due componenti SMD dal file. J2 ha 16 pad PTH e due NPTH. Per definire il passaggio SMD, la gestione delle asole di J1 e il montaggio THT di J2 serve concordare il processo con il montatore. [Dettaglio pad e attributi](verification.json)

## Coordinate e processo di montaggio

- Il profilo base esporta l'origine del **footprint**. Su entrambe le facce usa `Xcsv = Xpcb`, `Ycsv = −Ypcb` e l'angolo PCB firmato. C434 (bottom) ha rotazione 90°, C443 (bottom) −90°. L'opzione `--bottom-negate-x` cambia il solo segno X sul retro, preservando Y e angolo. L'origine drill/place vale (0; 0) mm, quindi l'opzione corrispondente produce gli stessi dati.
- Tutte le 378 origini cadono entro il contorno PCB, il cui ingombro è 90 × 40 mm. Il controllo riguarda il punto di ancoraggio. Ingombro del corpo, battuta dei connettori, accesso ugello, aperture stencil e montabilità dei package richiedono verifiche distinte.
- Le correzioni di sourcing U22/U23 `C138714` e U26 `C43590` sono presenti nei campi PCB e le tre parti sono esportate. Il CSV nativo contiene valore e package. I codici LCSC e le regole di montaggio continuano a dipendere dalla BOM riconciliata e dal processo scelto.
- Prima della consegna di produzione, il montatore deve confermare origine macchina e vista del retro, regola di rotazione e pin 1 per libreria, eventuale offset tra origine CAD e punto di presa e trattamento dei componenti misti. Il CSV allegato è il riferimento di audit KiCad.

Il precedente [audit BOM](../bom-batch13-pwr-local.md) verifica identità e sourcing in un checkpoint storico. La ricerca nel progetto non ha trovato una riconciliazione precedente dell'export posizioni su tutti i riferimenti LCSC.

## Riproduzione

Base LCSC `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il programma copia PCB e progetto in una directory temporanea, esegue dieci profili di `kicad-cli pcb export pos` e riconcilia ogni riga con `pcbnew`. Due esecuzioni hanno prodotto gli stessi byte per tutti i CSV, l'inventario e il report.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/dfm-pos-lcsc
scratch=$(mktemp -d)
"$p" -B "$r/reconcile.py" "$scratch"
for f in smd.csv reconciliation.tsv verification.json; do
  cmp "$scratch/$f" "$r/$f"
done
```
