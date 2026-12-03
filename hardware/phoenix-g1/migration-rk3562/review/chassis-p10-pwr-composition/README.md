# Composizione del bypass PWR e di CHASSIS-P10

Il replay aggiunge al candidato `layout-pwr-1v8a-contact.json` il solo segmento CHASSIS da 0,40 mm su F.Cu, UUID `6bc68fe4-e283-54a9-b34f-20f3f3868d60`, tra J2.P10 e J2.SHIELD0. Il candidato PWR di origine ha SHA-256 `1afb68a2c683cd364cc7046079fc671257d8911779725a60b1c1ac4c3c24de1b`. Il PCB composito rifillato e ricaricato ha SHA-256 `bc82ae7c8a7e1eaf1f3f5a8aaf45696667bc45ef45b171aa716316d860db6e78`, riprodotto byte per byte in due directory private.

Il DRC nativo conta **287 unioni aperte su 188 reti** e conserva tutte le **121 firme** per tipo, severità, oggetto e coordinate del candidato PWR. Il PCB combinato col selettore conserva le medesime firme e conteggi e verifica **919 coppie layout e quattro USB**. Il confronto integrale delle partizioni delle piazzole rileva soltanto la fusione P10–SHIELD0 rispetto a PWR. SHIELD1 resta un'isola distinta. Rimuovere il nuovo segmento in memoria riapre P10–SHIELD0 e conserva le 918 coppie del candidato PWR, oltre ai sette controlli locali su bypass, alimentazione e massa.

Il confronto esatto dei poligoni GND dopo refill dà zero perdita e zero guadagno su In1 e In4, sia rispetto al candidato PWR sia rispetto al checkpoint adottato PHY_CFG_EXT. Il nuovo segmento mantiene l'intersezione in proiezione di 0,651001 mm² con ciascun piano. Il confronto per UUID e geometria conserva tutto il rame PWR. Le qualifiche elettriche dei due interventi restano aperte. Le copie di prova non sono state adottate.

## Riproduzione

Dalla radice del worktree, usare il Python di KiCad come `$K` e indicare come `$pwr` il percorso del checkpoint PWR. Il programma legge i due checkpoint e scrive solo nella directory privata indicata.

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
R=hardware/phoenix-g1/migration-rk3562/review/chassis-p10-pwr-composition
export PYTHONPATH="$PWD/hardware/phoenix-g1/tools"
scratch=$(mktemp -d)
"$K" -B "$R/compose.py" "$pwr" "$E/phy-power-parallel/layout-eth-cfg-ext.json" "$scratch/native"
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$scratch/native/checkpoint.json" \
  --output "$scratch/native/usb.json"
```

Per controllare la partizione fisica usare `review/gnd-chassis-p10/native/pad_groups.py` sui file di origine e ricaricato. Per conservare il PCB USB temporaneo e confrontare le 121 firme per oggetto e coordinate, usare i flag `--write-temporary-board` e `--check-temporary-board` nella procedura del lotto P10. I risultati numerici e gli hash sono in `evidence.json`.
