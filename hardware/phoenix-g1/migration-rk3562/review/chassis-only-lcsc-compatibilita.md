# Compatibilità fra composizione CHASSIS e correzione LCSC

Il replay della composizione **CHASSIS-only** (199ff507) nel worktree `/tmp/phoenix-eth.dkaxPi` ha riprodotto il PCB archiviato. La [patch LCSC](eth-cfg-ext-lcsc-fields.patch) (e435edd) si applica alla copia senza fuzz e cambia solo U22/U23 da C90627 a C138714 e U26 da C81563 a C43590. L’inversione della patch restituisce esattamente il replay originale. Checkpoint adottato e sorgenti dei worktree conservano i loro hash. [Risultati verificati](chassis-only-lcsc-compatibilita.json)

| Verifica | Esito |
|---|---|
| Replay CHASSIS-only | SHA-256 `289144f62925a658cb694f06023cf12078276be524cb3eaf2df07bd666ff5bc4`, identico all’archivio. |
| Copia con correzione LCSC | SHA-256 `5821c3a9d92925bea85dbc95650c8bb92d241efefeefcc7497b49db3fb95a6b3`. |
| Parità geometrica | Mascherando i soli tre valori `LCSC Part`, i PCB sono identici byte per byte, SHA-256 `0a5aa3eefe586e20a628fcc4d661fa49f44cbd4284e6694658f287b05cc0d940`. Valori, footprint, posizioni, orientamenti e faccia dei 378 riferimenti coincidono. |
| DRC nativo | KiCad 10.0.7 conserva le 121 firme `via_dangling`, per tipo, severità, UUID e coordinate. Restano 287 aperture su 188 reti, con identico conteggio per rete. |
| Connettività | Le 2.008 istanze di piazzola restano nelle stesse 899 isole con gli stessi nomi di rete. Passano tutte le 919 coppie del checkpoint in entrambe le versioni. |
| Export | CSV posizioni e IPC-D-356 identici byte per byte. L’export BOM nativo dello schema candidato ha 360 righe e concorda con il prospetto di revisione per 355 MPN/codici in 83 gruppi. Le discordanze dei campi PCB compilati scendono da tre a zero. [Distinta di revisione](bom-batch13-pwr-local-jlc.tsv) |
| Selettore USB | Il verificatore combinato passa 919 coppie di layout e quattro del selettore prima e dopo, con 287 aperture e zero nuove violazioni. |

Il verificatore USB elenca U22/U23/U26 in `changed_footprint_poses` sulla copia corretta perché confronta interi record footprint. Le tre voci aggiunte corrispondono ai metadati e le pose native coincidono. Il checkpoint PHY_CFG_EXT resta `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La compatibilità riguarda questa composizione e questa correzione. Qualifica EMC, ESD, surge e assemblaggio restano aperti.

## Riproduzione

Dalla radice del worktree di replay, applicare la patch del worktree BOM alla directory temporanea. KiCad 10.0.7 è richiesto per riprodurre DRC ed export.

```sh
set -e
HW=hardware/phoenix-g1
E="$HW/migration-rk3562/experiments"
H="$HW/migration-rk3562/review"
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
PATCH="/tmp/phoenix-bom.JwP8K3/$H/eth-cfg-ext-lcsc-fields.patch"
LAB=$(mktemp -d)
export PYTHONPATH="$PWD/$HW/tools"
"$K" -B "$H/chassis-only-composition/replay.py" \
  "$E/phy-power-parallel/layout-eth-cfg-ext.json" \
  "$H/chassis-shield1-c2008-bypass/evidence.json" "$LAB/original"
printf '%s  %s\n' \
  289144f62925a658cb694f06023cf12078276be524cb3eaf2df07bd666ff5bc4 \
  "$LAB/original/phy-joint.kicad_pcb" | shasum -a 256 -c
cp -R "$LAB/original" "$LAB/corrected"
patch -F 0 -d "$LAB/corrected" < "$PATCH"
python3 - "$LAB/corrected" <<'PY'
import hashlib, json, sys
from pathlib import Path
folder = Path(sys.argv[1])
board = folder / "phy-joint.kicad_pcb"
digest = hashlib.sha256(board.read_bytes()).hexdigest()
assert digest == "5821c3a9d92925bea85dbc95650c8bb92d241efefeefcc7497b49db3fb95a6b3"
checkpoint = folder / "checkpoint.json"
item = json.loads(checkpoint.read_text())
item.update(board=str(board.resolve()), sha256=digest)
checkpoint.write_text(json.dumps(item, indent=2) + "\n")
PY
for state in original corrected; do
  P="$LAB/$state"
  "$CLI" pcb drc --format json -o "$P/drc.json" "$P/phy-joint.kicad_pcb"
  "$CLI" pcb export ipcd356 -o "$P/test.d356" "$P/phy-joint.kicad_pcb"
  "$CLI" pcb export pos --format csv --units mm --side both \
    -o "$P/positions.csv" "$P/phy-joint.kicad_pcb"
  "$K" -B "$E/usb-current-selector/verify_layout_delta.py" "$P/checkpoint.json" --output "$P/usb.json"
done
cmp "$LAB/original/test.d356" "$LAB/corrected/test.d356"
cmp "$LAB/original/positions.csv" "$LAB/corrected/positions.csv"
"$CLI" sch export bom --fields Reference,Value,Footprint,MPN,JLCPCB \
  --labels Reference,Value,Footprint,MPN,JLCPCB -o "$LAB/schematic-bom.csv" \
  "$E/phy-power-parallel/runs/schematic-mdio/integrated/phoenix-g1.kicad_sch"
```

Per confrontare la partizione fisica, ricaricare entrambe le copie con pcbnew, eseguire `BuildConnectivity()` e associare l’UUID di ciascun pad all’insieme degli UUID delle piazzole restituiti da `GetConnectedItems()`, incluso l’UUID di origine. Confrontare anche il nome di rete e verificare nelle isole le coppie elencate nei checkpoint temporanei.
