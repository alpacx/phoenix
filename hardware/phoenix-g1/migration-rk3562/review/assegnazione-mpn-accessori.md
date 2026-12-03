# Proposta di assegnazione MPN per i passivi U8101

La [patch](assegnazione-mpn-accessori.patch) è applicabile alle copie dello schema candidato MDIO e del prospetto BOM di revisione. Aggiorna i campi MPN/JLCPCB per cinque riferimenti già presenti e le corrispondenti quantità nel prospetto. L’assegnazione è una proposta documentale. [Evidenza elettrica dei candidati](qualifica-documentale-passivi-accessori.md)

| Riferimenti | MPN | JLCPCB | Quantità nel prospetto |
|---|---|---|---:|
| C8101, C8102 | CL05A105KA5NQNC | C52923 | 38 → 40 |
| C8103 | 0402B223K500NT | C1532 | 1 → 2 |
| R8102, R8103 | 0402WGF1003TCE | C25741 | 9 → 11 |

Il prospetto candidato passa da 355 a 360 riferimenti codificati in 83 gruppi, di cui 359 siti fisici e DS1 fuori PCB. Il listino storico del 30 novembre passa da 94,8035 a 94,8193 USD per i siti PCB e da 96,6443 a 96,6601 USD includendo DS1. I campi di prezzo e approvvigionamento conservano la data di acquisizione. Il subtotale è indicativo e l’export resta di revisione.

## Verifiche

- Lo schema normalizzato rimuovendo solo i nuovi campi JLCPCB e ripristinando `UNQUALIFIED` nei cinque MPN coincide byte per byte con l’originale. Impronte, geometria schematico, valori, posizioni, orientamento, attributi e cablaggi coincidono.
- Gli export XML KiCad 10.0.7 coincidono dopo normalizzazione di data, percorso del progetto e dei soli MPN/JLCPCB di quei cinque riferimenti. Restano 602 voci di rete e 1.996 assegnazioni nodo-rete, inclusi i terminali senza connessione esplicita individuati da KiCad. SHA-256 XML normalizzato `ce4d1020f870bd6312c14ceec9f66a629e9a1b36e8d32364d56d442cec3b78f4`.
- Nei due export BOM nativi restano 360 righe e cambiano esattamente i campi MPN/JLCPCB dei cinque riferimenti. I 360 abbinamenti della proposta concordano con il TSV aggiornato, usando il codice di libreria Import_C… come ripiego dove già previsto.
- Applicazione e inversione della patch verificate confrontando i file byte per byte su copie. Il PCB eth-cfg-ext resta con SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La proposta non contiene alcun PCB.

## Riproduzione

Dalla root del repository con KiCad 10.0.7. Applicare la patch esclusivamente alle copie.

```sh
set -e
HW=hardware/phoenix-g1/migration-rk3562
SRC="$HW/experiments/phy-power-parallel/runs/schematic-mdio/integrated"
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
LAB=$(mktemp -d)
for state in original proposal; do
  mkdir "$LAB/$state"
  cp "$SRC/"*.kicad_sch "$LAB/$state/"
  cp "$HW/review/bom-batch13-pwr-local-jlc.tsv" "$LAB/$state/"
done
printf '%s  %s\n' \
  4e82a87bd56777520218136a05af6b6924501faaac7e8330054f40d73ed36d57 "$LAB/original/expansion-power.kicad_sch" \
  d00fd73d702c10eb2cff4b56e32dca275e13feeb33449b90747a6243ddeaa183 "$LAB/original/bom-batch13-pwr-local-jlc.tsv" | shasum -a 256 -c
patch -s -F 0 -d "$LAB/proposal" < "$HW/review/assegnazione-mpn-accessori.patch"
printf '%s  %s\n' \
  c45fc0cfd8f1f2275bb98e8834799490323896f515f2367772ea6cc560cc40f2 "$LAB/proposal/expansion-power.kicad_sch" \
  d6837f0dff6303c2fb6d6fb9b76c33c7a60ff15ab8245922e833741ac064410b "$LAB/proposal/bom-batch13-pwr-local-jlc.tsv" | shasum -a 256 -c
for state in original proposal; do
  SCH="$LAB/$state/phoenix-g1.kicad_sch"
  "$CLI" sch export netlist --format kicadxml -o "$LAB/$state/netlist.xml" "$SCH"
  "$CLI" sch export bom --fields Reference,Value,Footprint,MPN,JLCPCB \
    --labels Reference,Value,Footprint,MPN,JLCPCB -o "$LAB/$state/bom.csv" "$SCH"
done
```

Per promuovere la scelta occorre definire il minimo effettivo in uscita e verificare bypass e transitori con la figlia, rampa e spunto, livelli FLT/EN e sequenza di reset e alimentazione. La curva tipica di C52923 indica circa 0,43 µF a 5 V, quindi un eventuale requisito di 1 µF effettivo richiederebbe un’altra parte. Rimangono aperte la connessione fisica di DS1 e la disponibilità PCBA effettiva. [Qualifica documentale](qualifica-documentale-passivi-accessori.md)
