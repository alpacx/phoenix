# Interferenza PHY_RXD1 con la tasca Wi‑Fi

Base `layout-eth-cfg-ext.json`, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La tasca documentata in `wifi-eth-cfg-ext` occupa x 61,80–64,57 mm e y 26,55–27,73 mm sul retro.

Nel modello di ricerca, deviare U5.24 verso l'isola R508.2/R525.1 lasciando libera la tasca non ha prodotto percorsi. Sono state provate tre finestre, quattro guardie e due forme del vincolo. La prima esclude le piste su tutti gli strati e le vie nella tasca. La seconda esclude le piste posteriori e le vie, permettendo il passaggio sugli altri strati. Restano fissi i tratti del ramo dal punto (64,015; 27,775) mm fino a R508.2 e R525.1. I risultati si riferiscono a piste da 0,20 mm e vie passanti ordinarie.

Una prova separata ha rimosso dalla sola memoria i cinque oggetti PHY_RXD1 indicati da `wifi-eth-cfg-ext/pocket.json` e rieseguito la stessa scansione delle pose Wi‑Fi. Su ciascuna delle quattro resistenze restano 288 pose con ingombri compatibili e zero pose con land liberi. Un tratto PHY_RXCLK interferisce in 286 pose e una via GND in 276. Il risultato include altre intersezioni, quindi i conteggi per oggetto si sommano con sovrapposizioni.

## Riproduzione

Usare il Python di KiCad e le coordinate di `evidence.json`. Per ogni riga RXD1 seguire il comando con i valori della riga. Per il caso `rear` usare una copia del router sostituendo il ciclo che imposta `track[l] |= ko` per ogni strato con `track[p.B_Cu] |= ko`, conservando `via |= ko`.

```sh
python3 hardware/phoenix-g1/tools/route_open_join.py "$board" /tmp/unused.kicad_pcb \
  --a U5.24 --b R508.2 --rip cfb87da4,fc46186b,fcdc36d0,3693e511,46eed6cf,56c52660,ecd02873 \
  --grid .025 --margin 2.5 --guard "$guard" --keepout "$box" --dry
```

Per riprodurre le pose sulla copia in memoria, riusare `wifi-eth-cfg-ext/pocket.py` inserendo il rilascio degli UUID elencati in `pocket_removed_uuids` prima di `nearby_geometry(board)`. Il programma originale verifica già lo SHA della base. Per la prova TX, eseguire `tx.py` passando il PCB del checkpoint e aggiungere `hardware/phoenix-g1/tools` a `PYTHONPATH`.

## Alternativa locale TX

La ricerca ha traslato soltanto la via GND `34504188…` nella finestra a est di U5. Sono state provate sette traslazioni fino a 0,35 mm oltre alla posizione originale. La maglia da 25 µm non trova alcun centro di via ordinaria raggiungibile da U5.15–20, con guardia di 0,35 mm o zero. Il rame frontale raggiungibile aumenta per alcuni pin, fino a 525 celle su U5.16, e i rami di reset e alimentazione rimangono fissi nel modello.

Il PCB CFG_EXT conserva il proprio SHA e le verifiche di connettività, DRC e ritorno. Le prove sono state condotte in memoria e non hanno prodotto un candidato.
