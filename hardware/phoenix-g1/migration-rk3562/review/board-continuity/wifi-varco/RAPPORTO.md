# WIFI_D1 con margine su In3

Padre rset-locale 45aff606b5db3386817fb34b6f0809fbdccb87d8, layout-auto-205-58492d32.json, SHA-256 58492d32f38ec50e78db81fa676b3b780312a79972298e248ecc2e7f51f63171. Candidato 6aec625285dc3a44c095d63f312ab1108f625788308c33ca878925d70da74781. Dalla radice con TMPDIR impostata eseguire `PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-wifi-varco.sh`.

U25.19 raggiunge R2011.1 con 15,579 mm da 0,20 mm e tre vie 450/200 µm. V25 resta aperto. FB2001 sale di 440 µm con nuovo ramo GND. Vie del convertitore e del PHY riposate. Rispetto alla prima posa WIFI_D1, MOSI arretra di 50 µm a y 19,83 e il 5 V da 1 mm si sposta di 20 µm a ovest verso nord e a est verso sud. Il ramo In2 resta da 0,8 mm.

[Verifica](verifica.json) dopo refill e ricarica con unica fusione dichiarata, 204 aperture su 168 reti, 1005 coppie pregresse e una nuova, 1210 controlli e quattro USB. [121 firme identiche](drc-delta.json) per oggetto e coordinate. Invariati progetto, regole e tabella librerie.

[Residui Gerber e fori](margini.json) in µm sulle piste modificate.

| Rete | Rame | Foro estraneo |
|---|---:|---:|
| +5V_MAIN | 5 | 60,50 |
| EXP_SPI_MOSI | 11,12 | 86,12 |
| WIFI_D1 | 9,28 | 109,28 |
| GND | 10 | 85 |
| WIFI_BUCK_OUT | 44,48 | 517,06 |
| +3V3_PHY | 5,16 | 80,16 |

Minimo anelli 6 µm, foro–land 80 µm. Nessun ritorno pregresso più distante. Masse comuni a 2,151, 0,828 e 2,577 mm dalle nuove vie. Fuori dalla fascia di 205 µm attorno agli anelli propri, WIFI_D1 ha riferimento continuo. La superficie senza riferimento di MOSI scende di 0,677 mm² su In4. Per il 5 V cresce di 0,754 mm² su In1 e 0,649 mm² su In4. Da qualificare CAM, ritorni dinamici, caduta di tensione, rumore del convertitore e temporizzazioni SDIO.
