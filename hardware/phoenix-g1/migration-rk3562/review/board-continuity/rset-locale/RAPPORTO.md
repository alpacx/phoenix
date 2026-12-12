# Polarizzazione del PHY

Da mdio-est, c5d6a37ec0013fc2e9192a92b6f41c5eaa35f04d, layout-auto-206-d49d2cce.json, SHA-256 d49d2cce912f8176b04b25c2d16249249507cbb16275d6665455bf026cb953f3. Copia 58492d32f38ec50e78db81fa676b3b780312a79972298e248ecc2e7f51f63171. Dalla radice con TMPDIR impostata eseguire `PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rset-locale.sh`.

R513 passa sul retro. U5.39 raggiunge R513.1 con 1,590 mm di pista da 200 µm e una PTH 450/200 µm. R513.2 raggiunge la massa di C522. C522 segue la dorsale da 1,55 mm mantenuta intera. R527 arretra per lasciare posto al ritorno del quarzo. Cambiano anche i raccordi locali di alimentazione, PHY_CFG_LDO1 e del quarzo.

Dopo refill e ricarica, 205 aperture su 168 reti. Unica fusione U5.39–R513.1. [Verifica](verifica.json) di 1004 coppie pregresse e una nuova, 1209 controlli e [quattro USB](selector.json). [DRC per oggetto](drc-delta.json) con 121 firme invariate, identici progetto, regole e tabella librerie.

## Margini residui delle piste in µm

| Rete | Rame | Fori |
|---|---:|---:|
| PHY_RSET | 0 | 87,03 |
| +1V0_PHY | 0 | 236,60 |
| +3V3_PHY | 21,00 | 121,00 |
| GND | 7,18 | 159,93 |
| PHY_CFG_LDO1 | 11,72 | 86,72 |
| PHY_XIN | 3,00 | 78,00 |
| PHY_XOUT | 3,54 | 78,57 |

[Gerber e forature](margini.json). A passo 400 µm su U5 l'isolamento raggiunge esattamente il minimo di 200 µm. Residuo anelli GND 3 µm, +1V0_PHY 3,57 µm e RSET 15 µm. Fra foro e land rimangono almeno 52 µm per le vie modificate e 99,38 µm per i passivi riposati. Ritorno comune di RSET a 1,264 mm. Nessuna via pregressa peggiora. Perdita di 0,665175 mm² per piano, sotto RSET e meno di 0,01 µm² sotto +3V3_PHY. Nessuna pista modificata fuori riferimento oltre gli antipad propri. Da qualificare CAM, montaggio posteriore, bypass di C522, avvio del quarzo e rumore sulla polarizzazione.
