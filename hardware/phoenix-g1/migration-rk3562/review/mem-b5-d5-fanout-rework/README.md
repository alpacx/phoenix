# MEM-B5-D5-FANOUT-REWORK

**Sospeso per vincolo geometrico.** U2.B5 (28,800; 2,825 mm) raggiunge già L403.2 su +1V1_LPDDR4. U2.D5 (28,800; 4,125 mm) è un’isola di un solo pad. Il raccordo richiesto avrebbe collegato D5 alla sorgente. Il saldo verificato è 0 chiusure, con 289 aperture su 189 reti.

Il lotto è registrato sul branch `feature/mem-b5-d5-fanout-rework` da `802b323ed6f941093bc35aa1a1018104d1e6ab65`, con padre Git `48ecfeb0f15dd2ec2202fd04fdb8b30a63ac1fb7`. Le prenotazioni del lotto e di `zona-B5-D5-fanout-rework` concordano su titolare, padre, worktree e finestra F.Cu x27,9–29,7, y2,0–4,8 mm. L’autorizzazione copre la sola riposa locale dei tratti DQ6/DQ7 e il nuovo raccordo, a land e fori fissi. Il manifest LCSC ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` e il PCB ricaricato ha SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.

Il BACKLOG registra i due tentativi Mac respinti e cita `c36b49b6`. La revisione manca fra gli oggetti Git locali. Le coordinate e gli UUID qui riportati sono rilevati direttamente dal checkpoint LCSC.

## Ipotesi di riposa ovest e aggiramento est

A ovest, il modello concede completa libertà a entrambi i tratti mobili, fino a ometterli dal calcolo. Con una pista di 0,200 mm e una clearance uniforme favorevole di 0,0762 mm, ogni ostacolo è dilatato di 0,1762 mm per rappresentare lo spazio interdetto alla mezzeria. A y = 3,475 mm le sezioni del land C4, delle due corone DDR fisse e del land C5 si sovrappongono. Coprono senza interruzione dal bordo ovest fino a x = 29,1262 mm. Le due corone DDR da 0,450 mm sono distanziate di 0,650 mm centro-centro. Restano 0,200 mm rame-rame contro i 0,3524 mm necessari, con un deficit di 0,1524 mm già nella condizione favorevole.

A est, l’ipotesi lascia liberi gli stessi due tratti. Dal punto (28,900; 3,475 mm), interno al land C5, il rame GND fisso sale in diagonale a (29,520; 2,855 mm) e prosegue in orizzontale oltre x = 29,700 mm. Questa polilinea si congiunge alla sezione ovest e forma una barriera continua da lato a lato della finestra. I due land da collegare giacciono interamente sui lati opposti della barriera. Il calcolo copre anche deviazioni combinate ovest–est senza imporre una griglia o angoli di posa. Ripristinare geometrie DDR aggiunge rame estraneo al rail e non può riaprire il varco.

| Fanout | Pad | Tratto F.Cu | Via fissa |
|---|---|---|---|
| DQ6_A | U2.C4 | `bf243471-71ff-40c5-adf0-6396910af4d0` | `a565e466-2d94-439a-b635-f4fa52044d2d` |
| DQ7_A | U2.B4 | `47800494-6965-4ff0-bcae-71be21f2fcb4` | `468f9b90-a47f-495a-a9f5-1ed06b7529c8` |

La prova usa una copia privata e lascia il rame intatto. Entrambi i fanout da 0,100 mm risultano integri dal pad alla via sul PCB ricaricato. Il DRC KiCad 10.0.7 conserva 121 firme `via_dangling` per tipo, severità, UUID e posizione. Le aperture coincidono per rete. Il verificatore del selettore USB ricarica la copia combinata e valida 917 coppie del layout più quattro del selettore. Il risultato riguarda il perimetro F.Cu prenotato e i vincoli CAD. Timing DDR e comportamento elettrico restano aperti.

## Riproduzione

Preparare in una directory privata una copia dei percorsi qui sotto mantenendo la struttura relativa. I file storici possono essere estratti con `git archive HEAD` seguito dai percorsi. Includere il PCB puntato dal manifest `layout-pmic-image-c468.json`, le librerie elencate nella tabella footprint del run LCSC e `hardware/phoenix-g1/tools/drc_regression.py`. Usare KiCad 10.0.7 con le librerie standard disponibili. Eseguire i comandi dalla radice della copia privata con il Python di KiCad.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
L="$E/phy-power-parallel"
R="$L/runs/eth-cfg-ext-lcsc"
S="$E/usb-current-selector"
M="$L/layout-eth-cfg-ext-lcsc.json"

kicad-cli pcb drc --format json -o drc.json "$R/phy-joint.kicad_pcb"
python3 - "$R" "$S" <<'PY'
from pathlib import Path
import sys
run, selector = (Path(arg).resolve() for arg in sys.argv[1:])
table = (run / "fp-lib-table").read_text()
(selector / "fp-lib-table").write_text(table.replace("${KIPRJMOD}", str(run)))
PY
python3 -B "$S/verify_layout_delta.py" "$M" --output usb.json
python3 -B /percorso/verify.py "$M" drc.json usb.json verification.json
```

[Script di verifica](verify.py) · [Esito riprodotto](verification.json)
