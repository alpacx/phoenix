# Riassetto coordinato locale RSET

Il PCB adottato `layout-eth-cfg-ext.json` ha SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La ricerca tratta il ramo da U5.38 a C522 come ramo +1V0_PHY da ripristinare e tiene fisso il quarzo. Valuta R513 sul retro per ridurre la lunghezza potenziale e riusare i ritorni locali.

Il rilascio del solo rame di superficie dei due rail lascia U5.39 senza accesso a una via ordinaria. Il rilascio anche del barile +1V0_PHY e del ramo posteriore C522 consente 17 siti RSET e due siti di ripristino +1V0_PHY. La massima separazione tra le due famiglie è 0,350 mm contro 0,650 mm richiesti da due via da 0,45 mm con 0,20 mm di distanza rame. Liberare anche il raccordo +3V3_PHY apre siti più lontani per il +1V0_PHY, ma non dà accesso a una via ordinaria da U5.40 per ripristinare quel raccordo.

La variante +3V3_PHY a due segmenti conserva la via esistente e la larghezza di 0,30 mm. Il controllo geometrico trova 1.408 configurazioni senza collisioni con rame estraneo. In sei campioni di questa famiglia, quattro siti RSET restano raggiungibili ma U5.38 non raggiunge una via per ripristinare il +1V0_PHY nel modello. Sul retro, delle 66.368 pose campionate per R513, 1.952 rispettano gli ingombri e nessuna è libera dal rame estraneo con i rami nativi fissi.

L'ipotesi indipendente sul lato TX rilascia in memoria il lancio +1V0_PHY di C514 e valuta anche lo spostamento della via GND accanto a U5. U5.18–20 acquistano rame frontale raggiungibile ma nessun centro da via ordinaria con guardia di 0,35 mm. Non emerge un candidato CAD per DRC, continuità e piani. Il PCB adottato e le sue 917 coppie layout e quattro USB restano invariati.

## Riproduzione

Dalla radice del progetto, con `$K` impostato al Python di KiCad:

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/eth-rset-coordinated
T=hardware/phoenix-g1/tools
pcb="$D/runs/eth-cfg-ext/phy-joint.kicad_pcb"
export PYTHONPATH="$PWD/$T"
"$K" -B "$R/dual.py" "$pcb" 4 38
"$K" -B "$R/dual.py" "$pcb" 4 39
"$K" -B "$R/dual.py" "$pcb" 5 40
"$K" -B "$R/rail.py" "$pcb"
"$K" -B "$R/rail.py" "$pcb" 1
"$K" -B "$R/poses.py" "$pcb"
"$K" -B "$R/tx.py" "$pcb" rail-ground
```

Per ripetere tutte le prove usare gli indici 0–5 per gli scenari di rilascio e per le sei geometrie +3V3_PHY. `evidence.json` contiene UUID, coordinate, conteggi e regioni.
