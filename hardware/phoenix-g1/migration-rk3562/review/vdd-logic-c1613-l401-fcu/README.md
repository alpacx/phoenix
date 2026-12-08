# VDD-LOGIC-C1613-L401-FCU

## Riscontro di avvio

Il branch della feature e il riferimento locale `origin/hardware` coincidono a `51aae835b4c37d7ee2a033aad62d771d4ad45321`. Il suo padre Git è `3830e3d56b9e90a76cfb52eb885e766551efe269`. I lock del lotto e delle zone `zona-C1613-sede-posteriore` e `zona-L401-uscita-frontale` riportano tutti il titolare `phoenix-server`, lo stesso padre, il worktree della feature e il perimetro del BACKLOG.

Il worktree operativo di `hardware` è pulito a `59b0dda`, due commit dietro al riferimento locale `origin/hardware`. Il BACKLOG su disco è privo della riga del lotto, presente come **In lavorazione** nel commit di prenotazione. Il punto 2 del BACKLOG richiede il riscontro nel registro operativo prima dell'avvio CAD. Il supervisore deve riallineare il worktree operativo e verificare la riga su disco. Il precedente C1612 documenta la stessa condizione di avvio sul proprio checkpoint.

## Evidenze del padre

Il [manifest LCSC](../../experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json) e il PCB concordano sullo SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il DRC archiviato rileva 121 `via_dangling` e 289 aperture. La verifica USB archiviata riporta 917 coppie di layout e quattro del selettore.

- C1613 è un 0805 su B.Cu, centrato a (30,75; 31,50) mm. Il raccordo GND da 0,30 mm `42e93018-f870-488f-a7b6-9c3fdad2048d` corre dal centro di C1613.2 a (29,80; 31,50) mm alla via GND fissa (28,95; 32,00) mm, diametro/foro 0,60/0,30 mm. Occorre ancora escludere derivazioni lungo il raccordo e verificare la conservazione del gruppo di massa prima della rimozione.
- Sul fronte il nodo VDD_LOGIC a (68,40; 11,70) mm è su piste da 0,80 mm. La via GND prevista a (69,20; 14,15) mm misura 0,60/0,30 mm. Il tratto Mac `a683aaed-8833-4014-b8bb-21ad98c3b15c` è identificato su In3.Cu.
- Nella posa nominale, i centri dei pad sarebbero (68,45; 12,25) e (68,45; 14,15) mm. I raccordi diretti verso il nodo VDD_LOGIC e la via GND misurerebbero rispettivamente 0,552 e 0,750 mm fra centri. Queste distanze sono geometriche. Posa, ingombri, isolamento, continuità e ritorni richiedono ancora le prove CAD. Restano da verificare entrambe le connessioni di C1613 e la continuità C431.1/C441.1 verso L401.2 dopo refill e reload.

Zero chiusure candidate e zero adottate. Il saldo documentato del padre è 289 aperture; il traguardo del lotto è 288. Il delta PCB e l'hash candidato restano da produrre dopo il riscontro operativo.

## Riproduzione

Dalla radice del worktree della feature:

```sh
H=hardware/phoenix-g1/migration-rk3562
G=$(git rev-parse --path-format=absolute --git-common-dir)
git worktree list
git rev-parse HEAD HEAD^ origin/hardware hardware
git log --oneline hardware..origin/hardware
git show "origin/hardware:$H/BACKLOG.md" | rg '^\| VDD-LOGIC-C1613-L401-FCU \|'
rg '^\| VDD-LOGIC-C1613-L401-FCU \|' "${G%/.git}/$H/BACKLOG.md"
for lock in VDD-LOGIC-C1613-L401-FCU zona-C1613-sede-posteriore zona-L401-uscita-frontale; do
  sed -n '/^owner=/p; /^parent=/p; /^worktree=/p' "$G/phoenix-task-locks/$lock/owner"
done
P="$H/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc"
sha256sum "$P/phy-joint.kicad_pcb"
jq '{violations: (.violations | length), apertures: (.unconnected_items | length)}' "$P/drc.json"
jq '{validated_layout_pairs, validated_selector_pairs, remaining_minimum_joins}' "$P/usb.json"
rg -n -B 8 -A 6 '42e93018-f870-488f-a7b6-9c3fdad2048d|a683aaed-8833-4014-b8bb-21ad98c3b15c|\(at 28\.95 32\)|\(at 69\.2 14\.15\)|\((start|end) 68\.4 11\.7\)' "$P/phy-joint.kicad_pcb"
```
