# Aggiramento posteriore di C2008 per SHIELD1

Nel PCB triplo `caa47a4070fc4df3a657b366643086547f7de85ae94e68b13e292a3d28040ffc`, la sezione stretta fra J2.P4 e C2008.2 può essere evitata. La ricerca estende la finestra all'inviluppo locale di J2 e impone di passare a est di x 75,55 mm fra y 21,25 e 22,75 mm. C2008, le reti MDI, i piani e le riserve restano fissi.

Il percorso posteriore con obiettivo 0,225 mm, pista da 0,20 mm e attacchi centrati misura 17,362 mm. Sul PCB ricaricato, SHA-256 `305cef7a18803ea3c5426d2e1ee4224d7077e14dacdaf282bedbc6984885e468`, la distanza minima è **0,225001 mm**, quindi 25,001 µm sopra il minimo nominale. I punti limitanti includono U23.1 ETH_MDI2_P, rame GND e un oggetto senza net. Il fronte non offre un percorso nella finestra. Sul retro, con passo 25 µm, non emergono percorsi a 0,230, 0,235 o 0,250 mm. Il coupon evita il passaggio stretto originale e mantiene margini da riesaminare insieme al futuro instradamento MDI.

| Grandezza | Coupon 0,212163 mm | Aggiramento est |
| --- | ---: | ---: |
| Lunghezza B.Cu | 14,821 mm | 17,362 mm |
| Contatto annular P10 | 0,061605 mm² | 0,061609 mm² |
| Contatto annular SHIELD1 | 0,045887 mm² | 0,045885 mm² |
| Intersezione in proiezione con ciascun piano GND | 2,503719 mm² | 3,011561 mm² |

Il maggior percorso aumenta la proiezione su ciascun piano di 0,507841 mm². Il refill non modifica i poligoni In1 o In4. Non ci sono sovrapposizioni col courtyard posteriore di C2008, a 0,045 mm dal rame aggiunto. La riserva meccanica più vicina è H8105 a 5,474 mm. L'audit descrive contatto, isolamento e proiezioni geometriche. EMC, ESD, surge e fabbricazione restano da qualificare.

Il DRC nativo mantiene 121 firme per tipo, severità, oggetto e coordinate, con 286 aperture. Le 919 coppie ereditate sono presenti e la sola fusione di partizione è SHIELD1 nel gruppo P10–SHIELD0. La copia combinata verifica 920 coppie layout e quattro proprie. Il taglio in memoria riapre SHIELD1 senza perdere coppie ereditate. Il coupon sperimentale resta in scratch e non è adottato.

## Riproduzione

Prima ricreare il triplo con le istruzioni di `chassis-p10-pwr-vbus/README.md`. Impostare `$triple` per la relativa directory privata e `$K` per il Python di KiCad.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
H=hardware/phoenix-g1/migration-rk3562/review
R="$H/chassis-shield1-c2008-bypass"
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
scratch=$(mktemp -d)
"$K" -B "$R/around.py" "$triple/phy-joint.kicad_pcb" B .225 .025 east > "$scratch/route.json"
python3 - "$scratch" <<'PY'
from pathlib import Path
import json, sys

directory = Path(sys.argv[1])
route = json.loads((directory / 'route.json').read_text())
evidence = {'shield1_read_only_study': {'screen': {'shield-fine-.2': route}}}
(directory / 'route-evidence.json').write_text(json.dumps(evidence))
PY
"$K" -B "$H/chassis-shield1-native/replay.py" "$triple" "$scratch/route-evidence.json" "$scratch/coupon" center
"$K" -B "$R/measure.py" "$triple/phy-joint.kicad_pcb" "$scratch/coupon/phy-joint.kicad_pcb"
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$scratch/coupon/checkpoint.json" --output "$scratch/usb.json"
```
