# VDD-LOGIC-C1612-RIPOSA-BCU

Verifica preliminare in sola lettura. Il commit di prenotazione della feature e il riferimento locale `origin/hardware` coincidono a `b0ecac7e5bcd1f3a816a522d52dfa42b501f260b`. Il padre Git è `ab8873555671c71e396678ca0be54854265abeb7`. Entrambi i lock, `VDD-LOGIC-C1612-RIPOSA-BCU` e `zona-C1612-banco-logic-posteriore`, indicano `phoenix-server`, questo padre e il worktree della feature. Il worktree operativo del branch `hardware` è a `d0b97698732d35396071575ade1a2cc46d09730a` e il suo BACKLOG su disco è privo della riga. I punti 1 e 2 del BACKLOG richiedono lock e riscontro nel registro operativo prima dell'avvio CAD. Il supervisore deve riallineare il registro operativo alla prenotazione già pubblicata.

Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) e il file PCB concordano sullo SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Le evidenze già archiviate per questo padre riportano 289 aperture su 189 reti, 121 segnalazioni `via_dangling` in KiCad 10.0.7, 917 coppie del layout e quattro verifiche USB. Per la ripresa, l'ispezione del PCB conferma il raccordo autorizzato GND da 0,30 mm tra (50,02; 22,15) e (50,02; 23,70) su B.Cu e la via GND esistente da 0,60/0,30 mm a (54,00; 21,80), UUID `9643c59d-5e34-48b7-8e07-37a356593197`. L'assenza di derivazioni sul raccordo resta da verificare prima di accorciarlo o rimuoverlo.

Il checkout iniziale era pulito. Zero chiusure candidate e zero adottate. Restano da eseguire le prove di posa e instradamento su copia privata, la verifica dell'accesso residuo verso il carico e tutti i controlli post-refill e reload. La posa iniziale prevista è (53,05; 20,75), pad 1 a nord, con C1612.1 verso C1610.1 e C1612.2 verso la via GND. L'obiettivo del lotto è 288 aperture.

## Riproduzione delle verifiche preliminari

Dalla radice del worktree della feature:

```sh
H=hardware/phoenix-g1/migration-rk3562
G=$(git rev-parse --path-format=absolute --git-common-dir)
git worktree list
git rev-parse HEAD HEAD^ origin/hardware hardware
git show "origin/hardware:$H/BACKLOG.md" | rg '^\| VDD-LOGIC-C1612-RIPOSA-BCU \|'
rg '^\| VDD-LOGIC-C1612-RIPOSA-BCU \|' "${G%/.git}/$H/BACKLOG.md"
for lock in VDD-LOGIC-C1612-RIPOSA-BCU zona-C1612-banco-logic-posteriore; do
  sed -n '/^owner=/p; /^parent=/p; /^worktree=/p' "$G/phoenix-task-locks/$lock/owner"
done
P="$H/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc"
sha256sum "$P/phy-joint.kicad_pcb"
jq '{violations: (.violations | length), apertures: (.unconnected_items | length)}' "$P/drc.json"
jq '{validated_layout_pairs, validated_selector_pairs, remaining_minimum_joins}' "$P/usb.json"
rg -n -B 7 -A 7 'e088fe31-dfb0-41aa-8e4c-d70e9e3bc0b1|\(at 54 21\.8\)' "$P/phy-joint.kicad_pcb"
```
