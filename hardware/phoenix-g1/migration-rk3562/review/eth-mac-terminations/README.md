# Terminazioni MAC nel corridoio U1

Base adottata `layout-eth-cfg-ext.json`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La ricerca copre ETH_TXD1, ETH_TXD2 e ETH_TXEN con rilascio temporaneo di rami locali. Le pose e le regole del PCB adottato restano fisse salvo le prove esplicite di rilocazione.

Sul rilascio del ramo frontale ETH_TXD3, una pista da 0,20 mm e 4,600 mm chiude ETH_TXD1 tra U1.AA2 e R502.1. Il DRC nativo della copia ricaricata conserva le 121 firme e 289 unioni aperte. L'apertura eliminata su TXD1 ricompare come apertura TXD3 tra U1.AB2 e R504.1. Due ricerche di ripristino TXD3, su F.Cu e sui quattro strati di routing, non trovano un percorso. La ricerca di R504 su 113.296 pose lascia 722 pose geometricamente libere e nessun contatto con la regione di AB2. Invertendo l'ordine e usando sei riserve geometriche, il router trova lo stesso ripristino frontale di 2,472 mm per TXD3 e nessuna chiusura TXD1. Il test di rilocazione R502 su questa geometria lascia 658 pose libere su 117.968 e nessun contatto con la regione AA2.

Sul lato ETH_TXD2 e ETH_TXEN, il rilascio separato e congiunto dei due gruppi GND locali non apre percorsi verso R503.1 o R505.1, anche con passo 12,5 µm e guardia via zero. I rilasci sono diagnostici e non dimostrano che si possa modificare il percorso di ritorno.

Il PCB adottato conserva le 917 coppie layout, quattro coppie del selettore USB e i riferimenti di massa verificati. La prova TXD1 resta esclusa perché interrompe TXD3.

## Riproduzione

Dalla radice del progetto, con `$K` impostato al Python di KiCad:

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/eth-mac-terminations
T=hardware/phoenix-g1/tools
pcb="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
export PYTHONPATH="$PWD/$T"
"$K" -B "$R/probe.py" "$pcb" d3
out=$(mktemp -d)
rip=08921fa5,1198342f,7a92b59d,82c83394,88d99c84,99a83ef0,99d6d000,dfc20673
"$K" -B "$T/route_open_join.py" "$pcb" "$out/txd1.kicad_pcb" \
  --a U1.AA2 --b R502.1 --grid .025 --margin 1.5 --layers F --rip "$rip"
"$K" -B "$R/pose.py" "$out/txd1.kicad_pcb"
"$K" -B "$T/route_open_join.py" "$pcb" "$out/txd3.kicad_pcb" \
  --a U1.AB2 --b R504.1 --grid .025 --margin 1.5 --layers F --rip "$rip" \
  --keepout 36.48,23.65,36.57,24.01
"$K" -B "$R/pose.py" "$out/txd3.kicad_pcb" --reciprocal
```

Per le prove GND usare gli UUID di `ground_release` in `evidence.json` con `--rip`, `--layers F,In2,In3,B` e `--margin 1.5`. Le prove separate usano `--grid .025 --guard .35` e il rilascio congiunto usa `--grid .0125 --guard 0`. Tutti i risultati vengono da copie, senza modifiche al checkpoint.
