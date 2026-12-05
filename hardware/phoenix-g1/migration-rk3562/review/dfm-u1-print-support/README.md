# DFM-U1-PRINT-SUPPORT

Quattro perni isolanti Ø2,00 mm sono incompatibili con i giochi richiesti sul checkpoint LCSC a retro popolato. Nel modello che mantiene anche i centri perturbati nella rispettiva finestra e nel rispettivo quadrante, il massimo diametro comune è compreso fra **1,053 mm verificati e 1,059 mm di limite superiore**. Il quadrante NO è limitato dal courtyard di **C1602**, con la foratura PTH Ø0,20 mm a (42,850; 16,100) a 0,001644 mm di distanza in più dal centro del perno verificato. Anche ammettendo che un centro perturbato esca dal quadrante o dalla finestra nominale, il limite superiore resta **1,141 mm**.

| Quadrante | X (mm) | Y (mm) | Gioco con Ø1,053 mm (mm) | Ostacolo più vicino |
|---|---:|---:|---:|---|
| NO | 42,574695 | 17,041101 | 0,250399 | C1602, B.CrtYd |
| NE | 48,600000 | 14,100000 | 0,326251 | PTH Ø0,20 a (49,500; 14,650) |
| SE | 50,000000 | 23,500000 | 0,282996 | PTH Ø0,20 a (50,650; 22,725) |
| SO | 39,000000 | 20,200000 | 0,404965 | C1621, B.CrtYd |

Il centro U1 (43,00; 20,00) rimane interno al poligono di appoggio con almeno 1,240957 mm di margine e la separazione fra le superfici dei perni rimane almeno 3,517439 mm. Entrambi i valori includono l'errore radiale di 0,10 mm per perno. Se Ø2,00 mm è un requisito dell'attrezzatura, serve un sostegno con una superficie di contatto sagomata o diversa. La soluzione a Ø1,053 mm ha 0,000399 mm di riserva sul gioco di studio. La stampa effettiva richiede la conferma di rigidezza, planarità e carico della dima e del PCB con l'assemblatore.

## Geometria e prove

Le coordinate sono quelle assolute KiCad, con Y crescente verso il basso, anche per gli appoggi posteriori. Le 478 aperture F.Paste di U1 corrispondono ai 478 pad. I centri A1, A27, AG1 e AG27 sono rispettivamente (36,50; 13,50), (49,50; 13,50), (36,50; 26,50) e (49,50; 26,50). Pad e aperture hanno lo stesso inviluppo x36,375–49,625 e y13,375–26,625 mm. La finestra dei centri del lotto è x35,75–50,25 e y12,75–27,25 mm.

- Il modello usa i contorni pieni B.CrtYd, gli inviluppi conservativi della grafica geometrica B.Fab, le aperture CAM B.Mask e i fori/asole Excellon (743 PTH, 7 NPTH). Gli NPTH sono esterni all'intorno di ricerca. Le aperture circolari usano le quote CAM, le altre la geometria nativa dei pad associati al flash. I fori dei via restano ostacoli anche se coperti da maschera. Per ciascun ostacolo si sottraggono dalla distanza al centro il raggio del perno, 0,10 mm di errore radiale e 0,002 mm di guardia geometrica. Il gioco richiesto è 0,25 mm.
- La griglia da 0,10 mm verifica 5.041 centri per quadrante. A Ø2,00 mm, nessun centro raggiunge il gioco richiesto. Sono state provate sia posizioni indipendenti sia un rettangolo simmetrico rispetto a U1, con separazione tale da evitare il contatto fra perni anche dopo l'errore radiale.
- La ricerca continua nel quadrante NO suddivide il quadrato in celle. La distanza dall'ostacolo più vicino può aumentare al massimo della semidiagonale rispetto al valore al centro di ogni cella, più 0,000003 mm per l'arrotondamento nativo. Il limite superiore vale quindi anche fra i nodi della griglia. La disposizione a diametro ridotto verifica insieme i quattro siti, i giochi, la separazione e il contenimento del centro U1.

[Misure e ostacoli per sito](measurements.json) · [Script di calcolo](study.py)

## Prenotazione e verifiche

Prenotazione phoenix-server su `feature/dfm-u1-print-support`, commit `f2c1bb666b3eb164fa42107ee96ad6a7407606be`, padre `c8c10a105f87a4f589c9b9e697d139202aa07394`. Riga in lavorazione verificata sul worktree hardware e sul riferimento locale `origin/hardware`, con lock del lotto corrispondente. L'autorizzazione riguarda il solo modello geometrico in lettura.

- [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json), SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, identico al padre della prenotazione. Il PCB predecessore del manifest ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
- Adottato e copia privata prima e dopo lo studio hanno SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
- KiCad 10.0.7 riproduce le 121 firme DRC `via_dangling` per tipo, severità, UUID e coordinate. Restano 289 unioni aperte su 189 reti, con lo stesso conteggio per rete. Il report del selettore USB coincide byte per byte con il checkpoint e verifica 917 coppie di layout e quattro controlli USB.
- Chiusure elettriche nette **0**, aperture **289 → 289**.

## Riproduzione

Dalla root, con KiCad CLI e Python con `pcbnew` 10.0.7 e librerie KiCad 10 disponibili. I comandi preparano una copia privata con la struttura di directory richiesta dal selettore USB.

```sh
P=hardware/phoenix-g1/migration-rk3562
LOT="$P/review/dfm-u1-print-support"
OUT=$(mktemp -d)
COPY="$OUT/hardware/phoenix-g1/migration-rk3562/experiments"
L="$COPY/phy-power-parallel"
mkdir -p "$L/runs" "$OUT/hardware/phoenix-g1/tools" "$OUT/cam"
cp hardware/phoenix-g1/tools/drc_regression.py "$OUT/hardware/phoenix-g1/tools/"
cp -R "$P"/experiments/{usb-current-selector,emmc-system,phy-compact-inductor} "$COPY/"
cp -R "$P"/experiments/phy-power-parallel/{layout-eth-cfg-ext-lcsc.json,layout-pmic-image-c468.json,hanrun-reviewed.pretty} "$L/"
cp -R "$P"/experiments/phy-power-parallel/runs/{eth-cfg-ext-lcsc,pmic-image-ldo-c468} "$L/runs/"
python3 - "$COPY/usb-current-selector/fp-lib-table" <<'PY'
from pathlib import Path
import re
import sys
path = Path(sys.argv[1])
path.write_text(re.sub(r'uri "/Users/[^"]*/experiments/', 'uri "${KIPRJMOD}/../', path.read_text()))
PY
R="$L/runs/eth-cfg-ext-lcsc"
B="$R/phy-joint.kicad_pcb"
M="$L/layout-eth-cfg-ext-lcsc.json"
kicad-cli pcb drc --format json -o "$OUT/drc.json" "$B"
kicad-cli pcb export gerbers --layers F.Paste,B.Mask,B.CrtYd,B.Fab -o "$OUT/cam/" "$B"
kicad-cli pcb export drill --excellon-separate-th -o "$OUT/cam/" "$B"
python3 -B "$COPY/usb-current-selector/verify_layout_delta.py" "$M" --output "$OUT/usb.json"
python3 -B "$LOT/study.py" "$M" "$OUT/drc.json" "$OUT/usb.json" "$OUT/cam" > "$OUT/measurements.json"
cmp "$LOT/measurements.json" "$OUT/measurements.json"
```
