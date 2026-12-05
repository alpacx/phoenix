# DFM-FIDUCIAL-OPTICAL-WINDOW

Il modello del checkpoint LCSC ammette tre fiduciali globali direttamente sul PCB per ciascuna faccia. Tutte le coordinate sono nel sistema assoluto KiCad in mm, con Y crescente verso il basso. Le coordinate del retro usano lo stesso riferimento scheda del fronte. L'assemblatore dovrà applicare la propria trasformazione per la posa sul retro.

| Faccia | Finestra x15–26, y0–8 | Finestra x77–90, y0–9 | Finestra x60–89, y30–40 | Base minima | Altezza minima garantita |
|---|---|---|---|---:|---:|
| Fronte | (15,10; 7,90) | (79,60; 6,00) | (80,50; 37,30) | 64,328 | 30,795 |
| Retro | (15,60; 4,40) | (87,50; 8,90) | (81,10; 36,70) | 71,841 | 27,665 |

Il fronte ha 145, 59 e 1.127 centri conformi sulle tre griglie. Il margine residuo più piccolo della terna è **0,224 mm** dalla riserva di H8102. Il pad J3.MP4 dista 7,862 mm dal centro nella seconda finestra. Sul retro, con 654, 727 e 2.516 centri conformi, il limite della terna è **0,848 mm** di margine presso la foratura PTH a (86,40; 6,60).

La seconda terna del fronte usa (16,50; 4,40), (80,00; 6,30), (80,40; 36,80) e conserva un margine minimo di 0,123 mm. La seconda terna del retro usa (15,20; 4,10), (87,00; 8,90), (80,90; 36,20) e conserva 0,675 mm. Anche queste terne superano le soglie di base 40 mm e altezza 20 mm. Le terne per faccia soddisfano la richiesta senza ricorrere a fiduciali sulle guide nel modello.

Con centri imposti uguali sui due lati, la griglia da 0,10 mm trova 92 punti nella prima finestra, zero nella seconda e 1.127 nella terza. Raffinando localmente la seconda finestra fino a 0,001 mm si trova una terna comune a (16,500; 4,400), (78,917; 1,606), (80,500; 37,300). Il margine residuo del secondo centro è **0,003484 mm** rispetto al PTH a (77,85; 3,00). I margini delle terne separate sono quelli riportati come esito principale.

[Misure e ostacoli per centro](measurements.json) · [Script di calcolo](study.py)

## Geometria

Ogni centro porta un disco di rame Ø1,00 mm, un'apertura maschera Ø2,00 mm e un campo ottico Ø3,00 mm. Il calcolo sottrae 0,10 mm di errore radiale indipendente per centro e 0,002 mm di guardia per la discretizzazione delle geometrie KiCad e le quote CAM. La griglia da 0,10 mm è arretrata sui quattro lati di ogni finestra di ricerca di 0,10 mm, così anche il centro perturbato rimane nella finestra. Si controllano separatamente la base tra i due centri alti e l'altezza del terzo. Per l'altezza si limita la variazione del prodotto vettoriale attribuendo fino a 0,20 mm di spostamento a ciascuno dei due vettori uscenti dal primo centro.

Il calcolo richiede un raggio libero di 1,50 mm verso ogni apertura di maschera esistente, serigrafia, foratura, bordo, inviluppo dei corpi e riserva meccanica attorno ai fissaggi. Controlla inoltre fino a 1,00 mm verso qualsiasi rame sulla stessa faccia, incluso il rame coperto da maschera, affinché l'apertura del fiduciale non lo scopra. Questo limite lascia anche spazio alla distanza rame–rame di 0,20 mm della classe predefinita. Il controllo dell'intera apertura di maschera è conservativo per il rame estraneo esposto. I contorni chiusi F.CrtYd e B.CrtYd sono trattati come inviluppi pieni. Per footprint senza courtyard sul lato di posa si usa l'ingombro dei disegni Fab disponibili. Sul fronte si includono le proiezioni massime di J2 e J3 dalla [review degli ingombri](../mech-connector-envelopes/README.md). La scheda figlia e gli utensili dell'assemblatore richiedono la verifica con la sequenza di montaggio effettiva.

L'analisi usa le forme native di pad, piste, serigrafia e zone riempite, le forature e asole Excellon e i flash CAM per i via. Il confronto CAM verifica anche il perimetro rettangolare 90 × 40 mm e censisce i tratti di serigrafia e courtyard per lato. Le distanze oltre 5 mm sono omesse dalle colonne locali. Il JSON riporta l'ostacolo più vicino per categoria, le distanze dai pad in rame di J3 dove presenti e i risultati delle ipotesi distinte.

## Base e controlli

Prenotazione phoenix-server su `feature/dfm-fiducial-optical-window`, commit di prenotazione `b968b588d563946e823ea88819318fce8c9a91ee`, padre `c1398c5c709782d4c24983b7077f7f8f27f27d7e`. La riga in lavorazione nel worktree `hardware`, il riferimento locale `origin/hardware` e il lock del lotto corrispondono. L'autorizzazione è di sola lettura e si limita alla variazione dei centri nel modello.

- [Manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json), SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`.
- PCB LCSC, SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` per l'adottato e la copia privata prima e dopo. PCB predecessore del manifest, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`.
- KiCad 10.0.7 riproduce 121 firme `via_dangling` per tipo, severità, UUID e coordinate. Le 289 unioni aperte su 189 reti coincidono per conteggio per rete. Il selettore USB riproduce byte per byte il report con 917 coppie layout e quattro verifiche USB.
- CAM con nove strati e 750 forature/asole (743 PTH, 7 NPTH). Sono riconciliati i tre NPTH Ø2,20 mm H8103 (21,00; 3,00), H8102 (83,00; 3,00) e H8105 (70,20; 34,00).
- Pad elettrici, rame, fori, componenti e connessioni conservati per identità del PCB. Chiusure elettriche nette **0**, aperture **289 → 289**.

## Riproduzione

Dalla root, con KiCad CLI e Python con `pcbnew` 10.0.7 e librerie KiCad 10 disponibili. I comandi preparano una copia privata con la struttura di directory richiesta dal selettore USB.

```sh
P=hardware/phoenix-g1/migration-rk3562
LOT="$P/review/dfm-fiducial-optical-window"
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
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.CrtYd,B.CrtYd,Edge.Cuts -o "$OUT/cam/" "$B"
kicad-cli pcb export drill --excellon-separate-th -o "$OUT/cam/" "$B"
python3 -B "$COPY/usb-current-selector/verify_layout_delta.py" "$M" --output "$OUT/usb.json"
python3 -B "$LOT/study.py" "$M" "$OUT/drc.json" "$OUT/usb.json" "$OUT/cam" > "$OUT/measurements.json"
cmp "$LOT/measurements.json" "$OUT/measurements.json"
```
