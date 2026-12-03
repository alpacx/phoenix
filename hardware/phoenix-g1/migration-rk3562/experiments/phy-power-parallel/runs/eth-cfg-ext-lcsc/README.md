# Candidato PHY_CFG_EXT con correzione LCSC

Il [manifest](../../layout-eth-cfg-ext-lcsc.json) parte dal [checkpoint PHY_CFG_EXT](../../layout-eth-cfg-ext.json). La [patch di revisione](../../../../review/eth-cfg-ext-lcsc-fields.patch) cambia tre campi `LCSC Part` delle istanze PCB. U22/U23 passano da C90627 a C138714, per TPD4E05U06DQAR. U26 passa da C81563 a C43590, per TPS62130RGTR.

| Verifica | Esito |
|---|---|
| PCB padre | SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` |
| PCB candidato | SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` |
| Geometria | Mascherando i soli tre valori modificati, i file coincidono byte per byte. Hash normalizzato `3ae424c65dab082c93488eccf7a47a525439ba3ea19fb17ba579bd661c5a8a37`. |
| DRC nativo | KiCad 10.0.7 conserva 121 firme `via_dangling` per tipo, severità, UUID e coordinate. Restano 289 aperture su 189 reti, con identico conteggio per rete. |
| Selettore USB | 917 coppie del layout e quattro proprie. Zero nuove violazioni, 289 aperture. |

Il verificatore USB elenca U22/U23/U26 in `changed_footprint_poses` perché questa voce deriva da differenze nei record footprint completi. Le pose delle tre istanze sono identiche. Il progetto, le regole e la tabella delle librerie del candidato coincidono con quelli del padre. Il DRC è stato eseguito in una cartella temporanea con i riferimenti libreria risolti rispetto al progetto di origine.

I risultati sono [verifica dei campi](verification.json), [DRC nativo](drc.json) e [prova USB](usb.json). La [revisione BOM](../../../../review/eth-cfg-ext-lcsc-fields.md) documenta anche parità di posizioni, IPC-D-356 e codici con la distinta nativa di questa stessa versione. Rimangono aperti il collaudo elettrico e la qualifica produttiva.

## Riproduzione

Dalla radice del repository integrato, con il Python di KiCad:

```sh
E=hardware/phoenix-g1/migration-rk3562/experiments
L="$E/phy-power-parallel"
R="$L/runs/eth-cfg-ext-lcsc"
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
"$CLI" pcb drc --format json -o /tmp/eth-cfg-ext-lcsc-drc.json "$R/phy-joint.kicad_pcb"
"$K" -B "$E/usb-current-selector/verify_layout_delta.py" \
  "$L/layout-eth-cfg-ext-lcsc.json" --output /tmp/eth-cfg-ext-lcsc-usb.json
```
