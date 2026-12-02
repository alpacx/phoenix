# Correzione dei codici LCSC U22 U23 U26 su copia di batch13-pwr-local

La [patch](batch13-pwr-local-lcsc-fields.patch) modifica tre valori `LCSC Part` nelle istanze del PCB. La copia si riconcilia con la distinta estratta da KiCad. Il [checkpoint adottato](../experiments/phy-power-parallel/layout-batch13-pwr-local.json) resta la sorgente originale.

| Riferimento | Campo prima | Campo dopo | MPN nello schema e valore sul PCB |
|---|---|---|---|
| U22 | C90627 | C138714 | TPD4E05U06DQAR |
| U23 | C90627 | C138714 | TPD4E05U06DQAR |
| U26 | C81563 | C43590 | TPS62130RGTR |

U7/U8/U9 mantengono C90627 e U17 mantiene C81563. I footprint condivisi e i loro ID restano quelli del checkpoint. Per U26, `Import_C81563` identifica la libreria del package RGT e il codice d’acquisto proviene dal campo JLCPCB del simbolo. Le librerie condivise conservano i codici predefiniti. Una futura riapplicazione dei footprint richiede un controllo dei campi sulle tre istanze. [Riconciliazione e motivazione dei codici](bom-batch13-pwr-local.md)

## Esito delle verifiche

- **Differenza semantica.** KiCad 10.0.7 rilegge 378 footprint e 2.008 istanze di piazzola sia prima sia dopo. Riferimenti, valori e ID dei footprint coincidono. Sui 26 campi `LCSC Part` PCB popolati, le discordanze con lo schema scendono da tre a zero.
- **Geometria e reti.** Sostituendo i soli tre valori `LCSC Part` con il token comune `<LCSC>` dentro i rispettivi footprint, le serializzazioni complete sono identiche byte per byte. L’hash del PCB normalizzato, che include tutta la geometria, è `aa6e5662988492388eeb5cce2785b0ed3090f92aec0c45106c5d52fb55c0d243`. Gli export nativi della posizione e IPC-D-356 risultano identici anche senza normalizzazione. Quest’ultimo confronta i dati di test delle reti, mentre l’uguaglianza del PCB normalizzato copre anche piste, vie, fori, contorno e riempimenti.
- **Distinta estratta.** L’export KiCad dello schema candidato restituisce 360 riferimenti, inclusi DS1 e i cinque passivi ancora senza MPN. Tutte le 355 righe con MPN e codice, ricavate dai campi JLCPCB con ripiego sull’ID `Import_C…` quando assente, concordano con gli 83 gruppi del prospetto di revisione. Sul PCB sono presenti 354 di queste 355 righe. I tre MPN e i tre codici dello schema concordano con la copia corretta. Il controllo si limita ai metadati e agli export di revisione. [Prospetto della distinta](bom-batch13-pwr-local-jlc.tsv) · [Passivi e DS1](passivi-accessori-e-ds1-batch13-pwr-local.md)
- **Riproduzione e reversibilità.** Applicata la patch a una seconda copia, il risultato coincide byte per byte con la prima copia corretta. L’inversione della patch restituisce esattamente il PCB d’origine. SHA-256 originale `750e92678362151ab986f7998f6e4f35aeaacca0d2d714ff8fcd9d0afc1aaf37`. SHA-256 della copia corretta `70678389cab930031fd9a0f246336c917c71958747526858ae9a0722cb4efd74`.

La revisione non include un nuovo DRC né una qualifica elettrica o produttiva. Restano aperti la selezione dei cinque passivi, la connessione DS1 e i controlli PCBA.

## Riproduzione

Dalla root del repository con KiCad 10.0.7. Il controllo SHA limita la patch alla revisione verificata. Tutte le scritture dei comandi qui sotto vanno nella cartella temporanea.

```sh
set -e
HW=hardware/phoenix-g1/migration-rk3562
EXP="$HW/experiments/phy-power-parallel"
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
LAB=$(mktemp -d)
mkdir "$LAB/original" "$LAB/corrected"
cp "$EXP/runs/batch13-pwr-local/phy-joint.kicad_pcb" "$LAB/original/"
printf '%s  %s\n' \
  750e92678362151ab986f7998f6e4f35aeaacca0d2d714ff8fcd9d0afc1aaf37 \
  "$LAB/original/phy-joint.kicad_pcb" | shasum -a 256 -c
cp "$LAB/original/phy-joint.kicad_pcb" "$LAB/corrected/"
patch -s -F 0 -d "$LAB/corrected" < "$HW/review/batch13-pwr-local-lcsc-fields.patch"
printf '%s  %s\n' \
  70678389cab930031fd9a0f246336c917c71958747526858ae9a0722cb4efd74 \
  "$LAB/corrected/phy-joint.kicad_pcb" | shasum -a 256 -c

for state in original corrected; do
  "$CLI" pcb export ipcd356 -o "$LAB/$state/test.d356" "$LAB/$state/phy-joint.kicad_pcb"
  "$CLI" pcb export pos --format csv --units mm --side both \
    -o "$LAB/$state/positions.csv" "$LAB/$state/phy-joint.kicad_pcb"
done
cmp "$LAB/original/test.d356" "$LAB/corrected/test.d356"
cmp "$LAB/original/positions.csv" "$LAB/corrected/positions.csv"

"$CLI" sch export bom --fields Reference,Value,Footprint,MPN,JLCPCB \
  --labels Reference,Value,Footprint,MPN,JLCPCB -o "$LAB/schematic-bom.csv" \
  "$EXP/runs/schematic-mdio/integrated/phoenix-g1.kicad_sch"
```
