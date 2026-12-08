# MEM-R1503-RZQ-RAIL

Candidato per revisione indipendente sul padre Git
`4e9672078f84a3d769178abd221ef318d94b5b43` e sul PCB LCSC SHA-256
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
Verificate la riga attiva del registro e le tre prenotazioni del lotto
(`MEM-R1503-RZQ-RAIL`, `zona-R1503-sede-sud`, `zona-R1503-tronco-mem`).
Coordinata di arrivo scelta dentro la finestra F.Cu riservata.
La connessione DDR_RZQ verso U1.1D4 appartiene al corridoio U1.

## Esito CAD

| Prova | Centro R1503 (mm) | Pista F.Cu (mm) | Nuove firme DRC | Aperture |
|---|---|---:|---:|---:|
| Verticale | 33,18 / 26,35 | 0,30 | 1 | 288 |
| Traslata a est | 33,40 / 26,35 | 0,40 | 4 | 288 |
| Ovest | 32,90 / 26,35 | 0,40 | 1 | 288 |
| Ovest 2 | 32,78 / 26,35 | 0,40 | 1 | 288 |
| Ovest 3 | 32,90 / 26,27 | 0,40 | 1 | 288 |
| **Diagonale** | **33,18 / 26,50** | **0,40** | **0** | **288** |

Le sei pose hanno superato le 917 coppie pregresse e la continuità
R1503.2–L403.2 dopo reload. Le pose verticale e ovest interferiscono con il
courtyard di R503. La posa est aggiunge anche un’interferenza di rame presso
R504 e una di serigrafia. Le firme con UUID e XY sono nella
[verifica](verification.json).

Nel candidato diagonale il pad 2 verso sud entra nel tronco +1V1_LPDDR4
da 1,40 mm con un raccordo F.Cu lungo 0,734 mm. La pista aggiunta raggiunge
l’interno del rame del tronco e sovrappone il pad per 0,177 mm². La
controprova di taglio sulla copia conferma che il pad riposato tocca anche
direttamente il bordo del tronco, con 0,107 mm² di sovrapposizione nominale.
Il raccordo aggiunge una sezione da 0,40 mm oltre il contatto diretto.
Le aperture complessive passano da 289 a 288 su 189 reti. Sul solo +1V1_LPDDR4
passano da 17 a 16. Il saldo
sul PCB condiviso resta zero in attesa di integrazione.

R1503.1 è isolato da R1503.2 e conserva DDR_RZQ. Il corridoio rettilineo verso
nord si restringe presso R503.1. La prova geometrica a nord-ovest, da
(33,18; 25,99) a (32,85; 25,46) mm con larghezza 0,20 mm, conserva almeno
0,338 mm verso il rame di altre reti fino al termine della finestra
esaminata. La distanza minima del pad R1503.1 è 0,309 mm e quella del
raccordo è 0,549 mm. La prova di accesso non aggiunge una pista al candidato.

Il delta riguarda la sola istanza R1503 e un nuovo segmento. Piste, vie, zone
e impostazioni preesistenti sono identiche fuori dal record di R1503.
Il confronto dei poligoni di massa dà area differenziale zero su In1 e In4
e copertura proiettata del 100% sotto il raccordo su entrambi gli strati.
Il DRC nativo KiCad 10.0.7 conserva le 121 firme per tipo, severità, UUID e XY.
La copia combinata ricaricata verifica 918 coppie di layout
(917 pregresse più R1503.2–L403.2) e quattro del selettore.
I risultati descrivono geometria e continuità CAD. Restano da qualificare
fabbricazione, comportamento elettrico e futuro collegamento DDR_RZQ.

SHA-256 candidato
`82505f4579e38383a50bb3c9c818170434ff49ceb6dbcf2e18f1bc4d5768a890`.
Il [delta diagonale](diagonal.patch) identifica l’UUID del raccordo
`ef321eb0-871d-562f-a83a-92b724c54df4` e la posa del resistore.
Il tronco verificato è `1b88bece-c8b2-48e8-a828-51522237dd9f`.

## Riproduzione

Dalla radice del worktree, preparare una copia privata con le dipendenze
tracciate. Il selettore e il suo padre storico vengono estratti da Git
anche nei checkout che escludono gli esperimenti storici.

```sh
WORK=$(mktemp -d /tmp/phoenix-r1503-replay.XXXXXXXX)
HW=hardware/phoenix-g1
EXP="$HW/migration-rk3562/experiments"
LOT="$HW/migration-rk3562/review/mem-r1503-rzq-rail"
git archive e2c51cacd192e35d147999d25a0c7b8b731db5f4 \
  "$HW/tools/drc_regression.py" "$EXP/usb-current-selector" \
  "$EXP/phy-power-parallel/layout-eth-cfg-ext-lcsc.json" \
  "$EXP/phy-power-parallel/layout-pmic-image-c468.json" \
  "$EXP/phy-power-parallel/runs/eth-cfg-ext-lcsc" \
  "$EXP/phy-power-parallel/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
  "$EXP/phy-power-parallel/hanrun-reviewed.pretty" \
  "$EXP/phy-compact-inductor" "$EXP/emmc-system/system/kicad" |
  tar -x -C "$WORK"
cp -R "$LOT" "$WORK/lot"
"$KICAD_PYTHON" -B "$WORK/lot/replay.py" "$WORK"
```

Usare Python con `pcbnew` e `kicad-cli` 10.0.7 visibile nel PATH, oppure
impostare `KICAD_CLI`. In un ambiente KiCad isolato montare la copia privata
in lettura e scrittura e passare il percorso visibile dall’ambiente.
Il replay su KiCad 10.0.7 ARM64 ha rigenerato il PCB diagonale byte per byte.
Sono trascorsi 5 min 10 s dal primo tentativo CAD alla verifica del replay
(13:05:53–13:11:03 UTC).
Il replay scrive i PCB e i risultati in
`experiments/phy-power-parallel/runs/mem-r1503` sotto la copia estratta.
