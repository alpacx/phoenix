# PWR-C414-SERVER

**Sospeso.** Il replay su LCSC chiude in CAD C414.1–U4.44 su PMIC_1V8A, conserva C414.2–U4.40 e lascia 288 unioni aperte. Il contatto si apre con erosione di 25 µm per contorno anche nella variante fine. Il tentativo con rame nuovo e rimosso interamente in F.Cu x60–66 y7–12 mm lascia un tratto GND pendente fuori zona. Saldo per l’integrazione 0.

## Provenienza e perimetro

- Branch `feature/pwr-c414-server`, delega `6b0ceb0d3b65d5048b6207828a838d156cbd5705`, padre `3f80ca375b2278e180c27113202ea5a184ab29d3`. La riga della delega è presente nel riferimento locale `origin/hardware`. Il lock `PWR-C414-SERVER` identifica il checkout e delega il lavoro sotto i lock `PWR` e `zona-U4-PMIC`.
- SHA-256 `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` confermato nel commit padre, sul PCB del checkout e sulla copia usata per KiCad 10.0.7 ARM64.
- Il replay completo di `3d71e24cdecfc3f93868930e4fc7d41afb718144` serve da controllo in copia privata. Include C415 e L403 e modifica rame fuori finestra. Il tentativo locale trasferisce il solo C414 da (87,50; 33,00) a (64,625; 9,750) mm e conserva gli oggetti di rame fuori finestra. Il vecchio ramo sul pad C414.2, UUID `796c1f27-8d96-4a3d-8194-b3edae7f89b1`, rimane scoperto a (87,980; 33,000) mm e produce una nuova firma `track_dangling`.

## Verifiche

| Prova | Area residua a 19 µm (mm²) | A 20 µm (mm²) | A 25 µm (mm²) | Delta DRC sul PCB di prova |
|---|---:|---:|---:|---|
| Replay storico | 0 | 0 | 0 | 0 |
| Replay fine, lancio arretrato di 2,25 µm | 0,000031138 | 0,000000060 | 0 | 0 |
| Trasferimento locale con rame esterno fisso | 0 | 0 | 0 | +1 tratto GND pendente |

La misura erode separatamente le approssimazioni poligonali conservative del pad U4.44 e della pista. Per un lancio arrotondato da 0,20 mm centrato sul piedino, con le piazzole ovali adiacenti a passo 0,35 mm e clearance 0,20 mm, il limite geometrico calcolato è circa 20,18 µm per contorno anche escludendo il ramo SYS dal calcolo. A 20 µm la variante fine conserva circa 0,06 µm². La tolleranza CAM effettiva resta da confermare.

Le 121 firme ereditate sono state confrontate per tipo, severità e UUID. Le tre prove passano 917 coppie ereditate, la nuova coppia, 6 controlli locali e 4 coppie del selettore USB sul montaggio temporaneo. In1 e In4 GND hanno differenza poligonale nulla. In1 copre l’intera proiezione delle piste aggiunte.

Il ramo comune +3V3_SYS verso la diramazione passa da 6,958 a 6,734 quadrati (−3,22%). La stima del solo rame di pista a 20 °C, assumendo spessore di 35 µm e resistività di 17,24 nΩ·m, passa da 3,43 a 3,32 mΩ. Restano aperte la verifica sotto carico e quella dei transitori.

Per riprendere servono una decisione sulla rimozione del tratto GND fuori finestra e un raccordo che superi il limite concordato di erosione CAM. PCB adottato, registro e lock sono rimasti intatti.

## Riproduzione

Dalla radice del repository, con Python di KiCad e `kicad-cli` 10.0.7 nel PATH. Il replay legge il delta Git e produce il rapporto sulla copia temporanea.

```sh
LOT=hardware/phoenix-g1/migration-rk3562/review/pwr-c414-server
PYTHONDONTWRITEBYTECODE=1 python3 "$LOT/replay.py" > "$LOT/verification.json"
```

[Rapporto numerico](verification.json) · [Replay](replay.py)
