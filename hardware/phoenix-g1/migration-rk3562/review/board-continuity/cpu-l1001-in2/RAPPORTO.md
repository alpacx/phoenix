# VDD_CPU fra U1 e L1001

Uniti i 15 pad del SoC ai 7 del regolatore. Il carico raggiunge direttamente L1001.2 da In2 e F.Cu, senza cambiare il ramo di misura di R1001 né alcun tratto CPU preesistente. Via aggiunta da 0,45/0,20 mm in (54,63 12,85). Dei 30,098 mm di percorso nuovo, 0,941 mm sono a 0,33 mm, 26,800 a 0,40 mm e gli ultimi 2,357 a 0,80 mm. La capacità di corrente è ancora da qualificare.

Registro `6416c6802a16b27c34d4a6481aaebf6c49a951a6`, manifest `layout-auto-174-78145b93.json` SHA-256 `a2cb5a46fd58c3c092a594d09597656586b9147b0ffbf3c4ced7049696a87195`. Padre `78145b9380b30c5098c023c1685eace44ba07099fb4e7e29a2043836b1098b50`. Candidato `b8d1e09d51426dafd04949707d6a295b01c4def577fb23d39ea4036213d1651c`. Dalla root con TMPDIR impostata e il registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-cpu-l1001-in2.sh

KiCad 10.0.7 con refill e ricarica. **173 aperture su 153 reti**. Un solo accorpamento sui 2.008 pad, da 459 a 458 gruppi, confermato da sei tagli indipendenti. Passano 1.036 coppie ereditate, la nuova, 579 controlli locali e quattro controlli USB aggiuntivi. Invariate per UUID, posizione, tipo e gravità le 121 firme via_dangling. Regole, impostazioni, librerie e progetto invariati.

## Dipendenze e margini

- Su In2 l’erosione conserva 164 µm sul ponte CPU e 199 su F. La GPU conserva 0,28 mm al passaggio di D0 e 0,40 altrove. +3V3_IO conserva 0,20 e 0,50 mm. C423 passa a (57,28 17,16), con raccordo da 0,50 mm. D0 cresce di 0,243 mm, WIFI_HOST_WAKE di 0,306. PHY_TXD1 si accorcia di 0,122 mm e ETH_MDC di 0,187.
- Fra le stesse biforcazioni di +1V1_LPDDR4 il ramo nord passa da 0,80 a 0,48 mm per 1,669 mm e quello sud da 0,60 a 0,94 mm per 6,078 mm. Erosioni indipendenti di 239 e 469 µm. La somma delle sezioni minime di rame cresce a parità di spessore. Occorre verificare come si distribuisce la corrente. Nessuna modifica alle piste o vie dei segnali LPDDR4 o USB, né all’area di U2.
- Minimi geometrici su sei Gerber ed Excellon in µm oltre i limiti. Pista–rame 4,992, pista–foro 8,250, land–rame 8,300, land spostato–foro 110, anello–rame 2,263, foro–land 9,127 verso TP10, foro–foro 183,439 e foro–rame 0,499 sui piani riempiti. Minimo radiale 125 e distanza minima fra courtyard 190. Per D0 verso gli anelli DDR, oltre alla regola da 76,2 µm si impongono almeno 160 µm alla pista e 180 all’anello. Misurati 166,164 e 183,439.

## Ritorni

Entrambi i piani conservano un solo poligono di massa e 302 vie comuni. Persi 0,4523 e recuperati 0,0875 mm² per piano. L’unico rame che intercetta la perdita è la nuova CPU entro il proprio antipad. Tutti i tratti e land modificati restano riferiti fuori dagli antipad propri. Distanza dalla via CPU alla massa comune più vicina 2,189 mm. Sette distanze crescono, riportate in mm con il prefisso UUID.

| Via | Rete | Prima | Dopo |
| --- | --- | ---: | ---: |
| 2821607 | WIFI_D1 | 1,846 | 2,176 |
| 5b58fb2 | VDDA0V9_PMU | 2,107 | 2,295 |
| 883fe13 | USB_AVDD_1V8 | 1,309 | 1,701 |
| b277185 | WIFI_CLK | 2,496 | 2,503 |
| d16f53a | +3V3_SYS | 1,487 | 1,924 |
| d68483b | EMMC_D0 | 2,279 | 2,408 |
| f822a67 | +3V3_SYS | 1,195 | 1,745 |

Da verificare su stackup reale la caduta di tensione, il riscaldamento delle vie, i transitori, i ritorni in frequenza, il timing e le tolleranze CAM. Il candidato non è qualificato per la produzione.
