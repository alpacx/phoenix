# MEM-U2-K3-RAIL-MAC

Il pad U2.K3 è separato da +1V1_LPDDR4 sul checkpoint LCSC
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Il tronco F.Cu `2e21455e-81a6-4b46-b69a-b60726357cac`, largo 0,35 mm,
raggiunge L403.2 già sul padre. I tre coupon uniscono il centro di K3
(27,200; 8,025) all'estremità del tronco (25,625; 8,200) con rame da
0,20 mm nel perimetro F.Cu x25,45–27,35 e y7,45–8,75 mm. Nessuna via
aggiunta. La verifica del delta conserva tutti gli oggetti di rame
preesistenti. Land e passivi restano fissi.

| Posa | Nuove firme DRC dopo ricarica | Ostacoli |
|---|---:|---|
| Diretta | 7 | Tre corti GND. La clearance alla via A1_A è 0,0422 mm contro 0,0762 mm richiesti. |
| Ortogonale | 10 | Quattro corti GND, tra cui il land K2. |
| Deviazione nord | 6 | Quattro corti sui gruppi GND e A1_A. Intercetta la via A1_A a (26,800; 7,700) e la sua pista. |

In tutte e tre le pose il DRC riporta un corto con la pista GND
`3318eaf8-7286-43c6-a6af-75984a72c6b3`, ancorata presso (25,970; 7,600).
Il DRC conserva le 121 firme del padre per tipo, severità, UUID e XY.
La riduzione di aperture da 289 a 288 in ciascun coupon coincide con
l'eliminazione del marker K3. I corti rendono tutte le pose inidonee alla
revisione per adozione. Saldo idoneo e adottato pari a zero.

Dopo ricarica sono verificate le 917 coppie del checkpoint e la nuova
continuità K3–L403.2. La copia con selettore USB ripete queste prove e le
quattro coppie USB. L'audit dei piani confronta le superfici GND su
In1 e In4 sul PCB salvato e ripete il confronto tra padre e coupon,
entrambi riempiti da KiCad. Su entrambi gli strati si misurano 0 mm²
di massa persa o aggiunta in ogni confronto. La mezzeria della deviazione
nord ricade sul riferimento In1 in 119 campioni su 187, rispetto alla
copertura di tutti i campioni nelle altre due pose. I raccordi misurano
da 1,585 a 1,842 mm, con resistenza geometrica stimata da 3,90 a 4,54 mΩ
assumendo rame da 35 µm a 20 °C. Restano da qualificare corrente,
caduta, disaccoppiamento e timing DDR su una posa priva di corti.

Una ripresa richiede coordinamento per riposare il raccordo GND comune
alle tre pose e riesaminare K2 e il fanout A1_A, oppure una nuova
assegnazione per un percorso multistrato con via e verifica dei ritorni.

## Riproduzione

Dalla radice del feature branch con KiCad 10.0.7 ARM64 e il Python incluso.
Il replay deriva dal lotto Mac U2.U5 e riusa `verify_layout_delta.py`,
`make_join_checkpoint.py` e il DRC nativo di KiCad. La directory temporanea
riceve i coupon e i report nativi, con SHA-256 e UUID nel JSON di evidenza.

```sh
p=hardware/phoenix-g1/migration-rk3562
r="$p/review/mem-u2-k3-rail-mac"
out=$(mktemp -d /tmp/phoenix-k3.XXXXXX)
ki_python=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$ki_python" "$r/trials.py" \
  "$p/experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc" "$out" > "$out/evidence.json"
cmp "$r/evidence.json" "$out/evidence.json"
```
