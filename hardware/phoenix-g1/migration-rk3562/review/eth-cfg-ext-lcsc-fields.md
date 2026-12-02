# Verifica dei campi LCSC sul checkpoint PHY_CFG_EXT

La [patch per eth-cfg-ext](eth-cfg-ext-lcsc-fields.patch) corregge `LCSC Part` in tre istanze. U22/U23 passano da C90627 a C138714, per TPD4E05U06DQAR. U26 passa da C81563 a C43590, per TPS62130RGTR. La patch è stata ricalcolata sul checkpoint adottato e applicata in una copia privata. [Checkpoint](../experiments/phy-power-parallel/layout-eth-cfg-ext.json) · [Dati di verifica](eth-cfg-ext-lcsc-fields.json)

| Verifica | Esito |
|---|---|
| Integrità | SHA-256 del PCB adottato `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. SHA-256 della copia corretta `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Applicazione e inversione della patch verificate byte per byte su copie. |
| Geometria | Mascherando i soli tre valori `LCSC Part` con `<LCSC>` in entrambe le versioni, i PCB sono identici byte per byte, SHA-256 `3ae424c65dab082c93488eccf7a47a525439ba3ea19fb17ba579bd661c5a8a37`. |
| DRC nativo | KiCad 10.0.7 ritrova le stesse 121 firme `via_dangling` in originale, copia corretta e archivio. In entrambe le copie ci sono 289 unioni aperte, con lo stesso conteggio per ciascuna delle 189 reti. Il ratsnest ha scelto 56 coppie rappresentative diverse fra le due copie e 49 anche fra due esecuzioni sullo stesso originale. |
| Connettività fisica | Identica appartenenza alle 901 isole e identici nomi di rete per tutte le 2.008 istanze di piazzola. Verificate le 917 coppie del checkpoint in entrambe le copie. |
| Export | File posizioni CSV e IPC-D-356 identici byte per byte. |
| Distinta | Export KiCad dello schema candidato con 360 righe. I 355 MPN/codici in 83 gruppi concordano con il prospetto di revisione. Sui 26 campi LCSC PCB compilati, le discordanze passano da tre a zero. U7/U8/U9 mantengono C90627 e U17 mantiene C81563. |

Il confronto ha verificato il PCB base. Il test combinato con il selettore USB rimane quello già documentato dal checkpoint adottato. Il PCB adottato è intatto. Il collaudo elettrico e la qualifica produttiva restano aperti. [Distinta di revisione](bom-batch13-pwr-local-jlc.tsv) · [Verifica USB del checkpoint](../experiments/phy-power-parallel/runs/eth-cfg-ext/usb.json)

## Riproduzione

Dalla root del repository che contiene il checkpoint eth-cfg-ext. Lavorare su copie e conservare il progetto KiCad, le regole e i riferimenti alle librerie del checkpoint.

```sh
set -e
HW=hardware/phoenix-g1/migration-rk3562
EXP="$HW/experiments/phy-power-parallel"
SRC="$(cd "$EXP/runs/eth-cfg-ext" && pwd)"
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
LAB=$(mktemp -d)
for state in original corrected; do
  mkdir "$LAB/$state"
  cp "$SRC/"phy-joint.kicad_{pcb,pro,dru} "$LAB/$state/"
  sed "s#\${KIPRJMOD}#$SRC#g" "$SRC/fp-lib-table" > "$LAB/$state/fp-lib-table"
done
printf '%s  %s\n' \
  dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0 \
  "$LAB/original/phy-joint.kicad_pcb" | shasum -a 256 -c
patch -s -F 0 -d "$LAB/corrected" < "$HW/review/eth-cfg-ext-lcsc-fields.patch"
printf '%s  %s\n' \
  8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255 \
  "$LAB/corrected/phy-joint.kicad_pcb" | shasum -a 256 -c
for state in original corrected; do
  PCB="$LAB/$state/phy-joint.kicad_pcb"
  "$CLI" pcb drc --format json -o "$LAB/$state/drc.json" "$PCB"
  "$CLI" pcb export ipcd356 -o "$LAB/$state/test.d356" "$PCB"
  "$CLI" pcb export pos --format csv --units mm --side both \
    -o "$LAB/$state/positions.csv" "$PCB"
done
cmp "$LAB/original/test.d356" "$LAB/corrected/test.d356"
cmp "$LAB/original/positions.csv" "$LAB/corrected/positions.csv"
"$CLI" sch export bom --fields Reference,Value,Footprint,MPN,JLCPCB \
  --labels Reference,Value,Footprint,MPN,JLCPCB -o "$LAB/schematic-bom.csv" \
  "$EXP/runs/schematic-mdio/integrated/phoenix-g1.kicad_sch"
```

Per le violazioni DRC confrontare `drc_regression.signatures` sui due JSON e sull’archivio del checkpoint. Per il ratsnest confrontare i conteggi raggruppati per rete. Per le isole ricaricare il PCB, chiamare `BuildConnectivity()` e associare l’UUID di ogni pad all’insieme degli UUID delle piazzole restituiti da `GetConnectedItems()`, incluso l’UUID di origine. Verificare anche che le coppie elencate in `verified_pairs` del checkpoint appartengano alla stessa isola.
