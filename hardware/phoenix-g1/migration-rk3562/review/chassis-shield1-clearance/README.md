# Clearance del ramo SHIELD1

La pista centrata originale su B.Cu raggiunge il minimo di 0,203001 mm presso tre piazzole, J2.P4 ETH_MDI1_P, J2.P6 ETH_MDI2_N e J2.P8 ETH_MDI3_P. Le tre misure appartengono allo stesso segmento, da (73,415; 16,585) a (73,415; 22,460) mm.

Due deviazioni del solo rame CHASSIS migliorano il margine. Entrambe mantengono lo strato, la larghezza di 0,20 mm e gli attacchi al centro dei due pad. Tutti gli oggetti MDI, le riserve e gli altri rami restano fissi.

| Variante | Lunghezza | Clearance effettiva minima | Oggetto |
| --- | ---: | ---: | --- |
| Obiettivo 0,205 mm | 14,812 mm | 0,205001 mm | Ramo GND `31e93e11…` |
| Obiettivo 0,210 mm | 14,821 mm | 0,212163 mm | J2.P4 |

La seconda deviazione passa a 0,212501 mm da C2008.2 GND, il cui pad è sul lato opposto del passaggio. Sulla sezione a y = 21,900 mm fra x = 73,250 e 73,550 mm, il massimo campionato ogni 1 µm è 0,214001 mm fra J2.P4 e C2008.2. Tenendo conto di mezzo passo, il limite continuo sulla sezione locale è circa 0,214501 mm. Il router non trova percorsi per 0,225 mm con passi di 12,5 e 10 µm. A passo 10 µm non trova percorsi neppure per 0,2125 o 0,215 mm nella finestra provata. Il margine di 25 µm richiesto non è raggiunto.

Entrambe le deviazioni rifillate passano il DRC nativo con 121 firme identiche per oggetto e coordinate, 286 aperture e 919 coppie ereditate più la chiusura SHIELD1. In1 e In4 sono poligonalmente identici al padre. La variante migliore, SHA-256 `5f4993cb7c49b9fa6c04dc9f7fabac7a8bf870c827d899d72b71d2baff5405f5`, verifica 920 coppie layout e quattro USB. Conserva contatti annulari di 0,061605 e 0,045887 mm². La rimozione in memoria del nuovo rame riapre SHIELD1 e conserva le coppie ereditate.

Nessun coupon è stato adottato. I risultati riguardano il corridoio locale su rame fisso.

## Riproduzione

Ricreare il PCB triplo come descritto in `chassis-p10-pwr-vbus/README.md`. Usare `$triple` per la relativa directory privata e `$K` per il Python di KiCad. Per ciascuna variante sostituire `$clearance` con `.205` o `.21`.

```sh
H=hardware/phoenix-g1/migration-rk3562/review
R="$H/chassis-shield1-clearance"
T=hardware/phoenix-g1/tools
export PYTHONPATH="$PWD/$T"
scratch=$(mktemp -d)
"$K" -B "$T/route_open_join.py" "$triple/phy-joint.kicad_pcb" "$scratch/unused.kicad_pcb" \
  --a J2.SHIELD0 --b J2.SHIELD1 --width .2 --clearance "$clearance" \
  --layers B --grid .0125 --margin 3.5 --dry > "$scratch/route.json"
python3 - "$scratch" <<'PY'
from pathlib import Path
import json, sys

directory = Path(sys.argv[1])
route = json.loads((directory / 'route.json').read_text().splitlines()[0])
evidence = {'shield1_read_only_study': {'screen': {'shield-fine-.2': route}}}
(directory / 'route-evidence.json').write_text(json.dumps(evidence))
PY
"$K" -B "$H/chassis-shield1-native/replay.py" "$triple" "$scratch/route-evidence.json" "$scratch/coupon" center
"$K" -B "$R/limiting_clearances.py" "$triple/phy-joint.kicad_pcb" "$scratch/coupon/phy-joint.kicad_pcb"
"$K" -B "$R/section.py" "$triple/phy-joint.kicad_pcb"
```
