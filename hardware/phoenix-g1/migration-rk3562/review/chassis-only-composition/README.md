# Replay dei soli rami CHASSIS

Il [checkpoint adottato PHY_CFG_EXT](../../experiments/phy-power-parallel/layout-eth-cfg-ext.json) ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La copia sperimentale aggiunge il segmento P10–SHIELD0 e il percorso P10–SHIELD1 che aggira C2008 a est. Da PWR e VBUS non viene importato alcun oggetto. Il PCB rifillato e ricaricato ha SHA-256 `289144f62925a658cb694f06023cf12078276be524cb3eaf2df07bd666ff5bc4`.

Il replay conserva gli 8.895 oggetti rame del padre e aggiunge 58 segmenti CHASSIS, uno sul fronte e 57 sul retro. Restano **287 aperture su 188 reti**. Il DRC conserva le **121 firme** per tipo, severità, UUID e coordinate. L'unico cambiamento di partizione fonde P10, SHIELD0 e SHIELD1. Il selettore verifica **919 coppie layout e quattro USB**. Su due copie ulteriori, il taglio di ciascun ramo riapre il proprio collegamento e conserva l'altro ramo e tutte le 917 coppie ereditate.

| Misura | Ramo P10–SHIELD0 | Ramo P10–SHIELD1 |
| --- | ---: | ---: |
| Strato e larghezza | F.Cu, 0,40 mm | B.Cu, 0,20 mm |
| Lunghezza | 3,861 mm | 17,362 mm |
| Distanza minima da rame estraneo | 0,680052 mm | 0,225001 mm |
| Contatto anulare P10 | 0,125118 mm² | 0,061609 mm² |
| Contatto anulare alla schermatura | 0,092283 mm² | 0,045885 mm² |
| Proiezione GND su ciascuno dei due piani | 0,651001 mm² | 3,011561 mm² |

Il limite MDI del ramo SHIELD1 è il pad **U23.1, ETH_MDI2_P**. La stessa distanza vale verso U23.10, privo di net, e due oggetti GND. L'identificazione per riferimento corregge la descrizione precedente, che attribuiva quel limite a J2.P5. In1 e In4 sono poligonalmente identici al checkpoint dopo refill. Le proiezioni rappresentano geometria CAD. La qualifica EMC, ESD, surge e dell'assemblaggio resta aperta.

Il PCB adottato e i checkout condivisi restano invariati. Il coupon non è adottato.

## Riproduzione

Dalla radice del worktree, con `$K` impostato al Python di KiCad:

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
H=hardware/phoenix-g1/migration-rk3562/review
R="$H/chassis-only-composition"
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
scratch=$(mktemp -d)
"$K" -B "$R/replay.py" "$E/phy-power-parallel/layout-eth-cfg-ext.json" \
  "$H/chassis-shield1-c2008-bypass/evidence.json" "$scratch/native"
"$K" -B "$R/clearances.py" "$E/phy-power-parallel/runs/eth-cfg-ext/phy-joint.kicad_pcb" \
  "$scratch/native/phy-joint.kicad_pcb"
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$scratch/native/checkpoint.json" \
  --output "$scratch/native/usb.json"
```

Per ripetere il confronto completo delle isole usare `review/gnd-chassis-p10/native/pad_groups.py` sui due PCB. I dati sono in `evidence.json`.
