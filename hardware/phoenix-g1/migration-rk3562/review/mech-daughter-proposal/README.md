# Phoenix LCSC · proposta meccanica per la scheda figlia

**Proposta accessoria per verifica meccanica.** Una sagoma a L mantiene J3 e i due fissaggi, lascia **397,622 mm²** dopo le riserve assunte e resta separata in pianta da J1, J2, U1 e U2. Restano da verificare gli ingombri verticali delle parti già presenti sotto la figlia, il modulo accessorio e il case.

[Contorno DXF](daughter-proposal.dxf) · [Contorno nativo KiCad](daughter-proposal.kicad_pcb) · [Vista 3D OpenSCAD](daughter-assembly.scad) · [Pianta e sezioni quotate](preview.png) · [Misure](metrics.json)

## Storico e datum

Nelle 29 schede storiche riesaminate, incluse `pmic-buck5/pcb/daughterboard-holes.kicad_pcb`, `stacked-expansion/mechanical/mounting-reservations.kicad_pcb` e i trial `mount-clearance/local`, i contorni chiusi misurano 90 × 40 mm e appartengono alla base, come confermano U1/U2 e J1/J2/J3 presenti nei file. Gli assi H8101/H8102 e le zone dei distanziali descrivono il montaggio. La ricerca nel progetto e nello storico dei file con nome figlia/daughter non ha trovato una sagoma separata della scheda accessoria. [Inventario delle 29 schede](board-evidence.json) · [Interfaccia storica](../../experiments/stacked-expansion/mechanical/mounting-interface.json)

Z = 0 è la faccia superiore PCB. La figlia è illustrata con lato inferiore a **Z +3,50 mm**, altezza nominale della coppia DF40 indicata nel progetto, e spessore di studio **1,00 mm**. Il contorno si riferisce a J3 (67,50; 2,50), H8101 (53,00; 4,00) e H8102 (83,00; 3,00). I due fori proposti sono Ø2,20 mm e distano 30,017 mm. Ciascun fissaggio ha una riserva tonda Ø5,40 mm. Il margine residuo fra riserva e bordo figlia è 1,30 mm per H8101 e 0,30 mm per H8102. Il margine H8102 è il primo da verificare con testa, rondella, errore di registrazione e tolleranze del case. La linguetta sud è a sbalzo rispetto ai due fissaggi, che sono entrambi vicini al bordo nord. J3 definisce il datum di accoppiamento, mentre carichi, flessione e criterio anti-inversione dipendono dal montaggio scelto. [Precedenti ingombri dei connettori](../mech-connector-envelopes/README.md)

## Area e scarichi

Il perimetro sta entro x 49,00–87,00 e y 0–22,50 mm. Lo scarico sud-est lascia fuori la proiezione RJ45. Il rientro sud-ovest libera la zona termica. Sono stati scelti smussi di raccordo fra la fascia nord e la linguetta per evitare spigoli vivi nella proposta. Il bordo nord coincide con quello della base, quindi va verificato il gioco verso il case su quel lato.

| Controllo XY | Misura |
| --- | ---: |
| Area lorda del contorno | 554,625 mm² |
| Area netta dopo i due fori | 547,022 mm² |
| Inviluppo utile dopo il margine bordo di 0,50 mm, riserva socket 12 × 5 mm e due riserve Ø5,40 mm | 397,622 mm² |
| Distanza da J1, inviluppo dimensionale superiore a datum fisso | 41,184 mm |
| Distanza da J2, inviluppo dimensionale superiore a datum fisso | 1,340 mm |
| Distanza dall'inviluppo massimo U1/U2 | 3,000 / 13,950 mm |
| Distanza dalla riserva termica proposta da 18 × 18 mm | 1,000 mm |

L'area utile è una misura planare. Il socket J3 occupa la zona riservata e 33 ingombri frontali della base si proiettano sulla figlia. Fra le priorità ci sono U4, L1001 e J2001, compreso il connettore coassiale accoppiato. Per leggere le sezioni, un esempio di bilancio usa 0,50 mm di sporgenza sotto la figlia e 0,30 mm di margine. Ne segue un'altezza disponibile di 2,70 mm per le parti della base in sovrapposizione, prima delle tolleranze non inventariate. Il margine di esempio e la riserva socket restano ipotesi di studio. [Elenco dei 33 riferimenti e aree proiettate](metrics.json)

## U1, U2 e dissipatore

- **U1 Rockchip RK3562 FCCSP478L.** Il datasheet v2.1, p. 17, quota A = **0,795 / 0,870 / 0,947 mm** minimo, nominale e massimo sul piano di appoggio. D ed E sono 13,80 / 13,90 / 14,00 mm. A comprende la geometria del package dal piano di appoggio, quindi non va aggiunta A1 una seconda volta. [Rockchip v2.1, disegno locale](../../../reference/rk3562-datasheet-v2.1.pdf)
- **U2 SK hynix H9HCNNN8KUMLHR-NME.** Il codice esatto compare nella tabella dell'ordine a p. 3 della scheda tecnica di famiglia. Il disegno p. 7 indica altezza **0,900 ±0,100 mm** sul piano C, massimo **1,000 mm**, con 10,000 ±0,100 × 15,000 ±0,100 mm in XY. Il limite viene dal package documentato. La misura del componente assemblato, comprese saldatura e tolleranze di montaggio, resta da fare. [SK hynix rev. 1.1, pp. 3 e 7](../../experiments/lpddr4-1gb/H9HCNNN8KUMLHR.pdf)
- La figlia proposta non copre U1 o U2. La riserva termica 18 × 18, centrata su U1 (43;20), è una proiezione di pianificazione senza altezza assegnata. Si sovrappone per 5,828 mm² al package massimo U2. Una piastra piana 16 × 16 centrata su U1 conserva 0,228 mm² di sovrapposizione potenziale a U2 e deve tenere conto anche di Y2001. Prima di TIM, la differenza fra U2 al massimo e U1 al minimo è **0,205 mm**. Una superficie di contatto U1 da 12 × 12 lascia 1,950 mm in pianta da U2. L'eventuale corpo del dissipatore fuori da quella superficie, TIM, battuta, precarico e staffa devono essere verificati nell'assieme. [Studio preesistente del dissipatore](../../experiments/phy-power-parallel/rk3562-spreader-xy.json)

## Riproduzione

Il file KiCad del coupon ha un solo contorno chiuso, due cerchi interni e nessun rame né footprint. Il DXF esporta `Edge.Cuts` in mm, con Y opposta al sistema KiCad. L'assieme OpenSCAD riusa la geometria dei connettori quantificata nel lotto precedente e contiene la base forata, la figlia proposta, i package U1/U2 e una riserva termica attivabile. L'anteprima mostra una pianta e due sezioni, con la sezione A–A attraverso U1 e B–B attraverso J3.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/3.9/bin/python3"
r=hardware/phoenix-g1/migration-rk3562/review/mech-daughter-proposal
scratch=$(mktemp -d)
"$p" -B "$r/board_data.py" "$scratch"
"$k/MacOS/kicad-cli" pcb export dxf --mode-single --layers Edge.Cuts --output-units mm \
  -o "$scratch/daughter-proposal.dxf" "$scratch/daughter-proposal.kicad_pcb"
python3 "$r/verify_dxf.py" "$scratch"
python3 "$r/layout.py" "$scratch"
cmp "$scratch/board-evidence.json" "$r/board-evidence.json"
cmp "$scratch/metrics.json" "$r/metrics.json"
```

Per l'anteprima Python servono le librerie già presenti Shapely e Matplotlib. Il verificatore riconcilia ogni segmento del DXF e i due cerchi con le coordinate del coupon nativo. Il PCB base è consultato in sola lettura.

Esecuzione osservata dalle 11:19:37 alle 11:27:15 CET, circa 7 min 38 s.
Due esportazioni hanno prodotto gli stessi dati, DXF, SCAD e PNG. La
geometria KiCad coincide tra le due esecuzioni, con UUID generati da KiCad
a ogni salvataggio. OpenSCAD 2021.01 ha esportato la revisione finale come
solido CGAL semplice.
