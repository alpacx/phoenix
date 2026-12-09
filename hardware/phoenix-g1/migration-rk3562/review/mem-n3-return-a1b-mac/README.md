# MEM-N3-RETURN-A1B-MAC

Il pad U2.N3 di +1V1_LPDDR4 è aperto rispetto al tronco alimentato da L403.2. Il DRC del padre adottato `layout-c1612-r1503` indica la tratta da (27,200; 9,975) a (25,725; 9,450) mm. Il PCB padre ha SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2` e 287 aperture su 189 reti. La presa in carico è in `d1c93cb1`. I lotti server sono rimasti fuori dalla finestra e dal replay.

Nella finestra F.Cu x25,55–27,45 e y8,85–10,55 mm, il coupon sposta il gomito dei segmenti GND `4b67ec30` e `e4511c05` a (26,870; 9,625) mm, con estremi fissi. Quattro tratti di 0,20 mm collegano N3 al tronco. La riposa mantiene il ritorno verso U4.69 e lascia il raccordo A1_B U2.P2–via alla geometria originaria. Le 921 coppie del checkpoint e le quattro USB passano anche sulla copia combinata con il selettore. Dopo refill e reload, la geometria dei piani GND In1/In4 è invariata. In1 copre 209/209 campioni sull'asse aggiunto.

Il coupon produce 286 aperture e conserva le 121 firme DRC pregresse. Introduce 15 segnalazioni per UUID e XY, inclusi sei corti, due incroci e sette violazioni di clearance. L'asse del raccordo misura 2,067 mm. La stima del solo rame aggiunto è 5,09 mΩ con spessore di 35 µm a 20 °C. La continuità del modello in presenza di corti non abilita verifiche sotto carico o di timing DDR. Esito sul PCB di lavoro **287 → 287**, con **0 chiusure ammissibili e 0 adottate**. In due replay il refill del solo padre ha cambiato 69 e 85 rappresentanti delle aperture a totale invariato. Il confronto dopo refill usa quindi il padre riempito nella stessa sessione e conserva le differenze per UUID e coordinate in `evidence.json`.

## Vincolo fisso

Le vie GND (26,370; 9,000) e (26,725; 9,625) e la via A1_B (26,800; 10,300) formano una barriera nord–sud nella finestra. I varchi rame–rame sono 0,194 e 0,229 mm, contro i 0,352 mm necessari già con 0,0762 mm di clearance su entrambi i lati. Al bordo nord il land oltrepassa la finestra di 0,150 mm e al bordo sud restano 0,025 mm, contro i 0,276 mm necessari. Spostare altre piste GND o A1_B nella stessa finestra lascia fissi questi tre land. Una ripresa richiede una geometria fuori da questa famiglia, con nuova delega per un attraversamento su altro strato o per la modifica del fanout delle vie.

## Riproduzione

Dalla radice del feature con KiCad 10.0.7 ARM64. Il replay riusa il coupon nativo del predecessore `5ade3c46`, il confronto rame di `make_join_checkpoint.py` e il selettore USB di `verify_layout_delta.py`. Il tempo del replay viene scritto su stderr.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/mem-n3-return-a1b-mac"
out=$(mktemp -d /tmp/phoenix-memn3.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/replay.py" "$p/experiments/phy-power-parallel/runs/c1612-r1503" "$out" > "$out/evidence.json"
stable='del(.baseline_refill_marker_changes, .trials[].refilled_removed_open_markers, .trials[].refilled_added_open_markers)'
jq -S "$stable" "$r/evidence.json" > "$out/recorded-stable.json"
jq -S "$stable" "$out/evidence.json" > "$out/replay-stable.json"
cmp "$out/recorded-stable.json" "$out/replay-stable.json"
```
