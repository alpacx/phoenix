# Replay nativo DQ2-FIRST-NORTH

Le tre configurazioni con ripristino EXP verso nord sono state realizzate su copie private del PCB PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Ogni copia contiene i tre fanout F.Cu, le vie standard da 0,45/0,20 mm, la deviazione EXP_GPIO1 su In2 e la pista DM0 verso la bocca ovest su In3. I rami locali originari DQ2/DM0 e il segmento EXP originale sono sostituiti per UUID. Il PCB salvato è stato riempito e ricaricato per il DRC nativo.

| Variante | Distanza rame DQ2–A13 | Distanza foro verso A13 / A14 | Esito |
| --- | ---: | ---: | --- |
| 0 | Cortocircuito con U8001.A13 | 0,0932 / 0,1303 mm | Cortocircuito, ponte di maschera e due violazioni foro |
| 1 | 0,0036 mm | 0,1286 / 0,1286 mm | Violazione rame e due violazioni foro |
| 2 | 0,0389 mm | 0,1639 / 0,1303 mm | Violazione rame e due violazioni foro |

I pad eMMC U8001.A13/A14 sono sul retro e senza net. Il DRC richiede 0,0762 mm di distanza rame per DQ2 verso A13 e 0,2500 mm di distanza foro. Ogni variante introduce inoltre un estremo DM0 pendente su In3 e una via DQ1 non instradata oltre il lancio. La bocca ovest (34,200; 12,050) mm appartiene al percorso di ricerca e la relativa prosecuzione verso la memoria resta assente sul PCB adottato.

Ogni copia conserva le 917 coppie ereditate, verifica i tre contatti sfera–via e mantiene i 366 oggetti ereditati del gruppo EXP_GPIO1 nello stesso gruppo dei nuovi segmenti. Il conteggio resta 289 aperture. Il confronto poligonale e il campionamento non trovano perdita di riferimento sotto le piste e i pad con una rete assegnata conservati. La nuova pista EXP su In2 è interamente coperta da In1. Per DM0 su In3 risultano 0,08508 mm² di pista senza proiezione GND In4. I dati dei piani e la copertura dei fanout frontali sono in `evidence.json`. Le variazioni locali di piano sono concentrate nelle regioni degli antipad. L'esame non qualifica accoppiamento, timing DDR o fabbricabilità.

Le tre varianti sono respinte per le nuove violazioni. Il PCB condiviso mantiene l'hash del checkpoint.

## Riproduzione

Dalla radice del worktree, con Python di KiCad e la directory dei rapporti della memoria come `$source`.

```sh
D=hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel
R=hardware/phoenix-g1/migration-rk3562/review/dq2-first-north-native
T=hardware/phoenix-g1/tools
export PYTHONPATH="$PWD/$T"
scratch=$(mktemp -d)
for trial in joint_triple_0 joint_triple_1 joint_triple_2; do
  "$K" -B "$R/replay.py" "$D/layout-eth-cfg-ext.json" "$source" "$scratch" "$trial"
done
```

La directory sorgente contiene `dq2-first-north.json` e `dq1-u1-fanout-restore.json`. Il programma verifica gli hash d'ingresso e conserva PCB, DRC e verifica solo nella directory privata indicata. Il replay ha riusato KiCad e i verificatori di progetto.
