# WIFI_D3 fra T26 e U25.15

Padre `layout-auto-186-bbf89953.json` in `ed4ab0d74ed8`, SHA-256 manifest `a78e668deb706bfa024dd65b60fbb512451053a21e60a206eba0c57044de1037`, PCB `bbf899536931e64c6fb2427a084f751d4ba549892f84ecc96a28ce5d18bf0f50`. Candidato `97b6459b80530cae0d09bb8d1b0692232a2aeaa9e70f888d66cb71d37bd6b31c`.

**185 aperture su 161 reti.** D3 esce in diagonale fra R26 e T27 e raggiunge U25.15 su F, In3 e B con due nuove PTH 450/200 µm. Il ramo R2013 resta connesso. Lunghezze planari complessive in mm, comprese le derivazioni ed esclusi i barilotti. D3 20,624, D0 18,880, D1 17,600 e CMD 16,816. Restano aperti D2 e CLK.

Per ricavare il passaggio spostati FB2001, C1612, C1628, C1639, C2005, C2006, R2014, C515, R516 e C1001. Riallineati i doppi fori di VBAT e +3V3_PHY, SDA, WAKE, le partenze del bus e i ritorni interessati. 18 PTH spostate con utensili e diametri invariati. Nessun movimento di U1, U25, connettori o riserve.

## Riscontri

- Refill e ricarica. Unica fusione dichiarata. 1.024 coppie pregresse più una, 131 controlli locali e 225 di banco, 1.381 in totale. Passano 88 controlli mirati anche sul padre e quattro USB sul combinato. Tutte le 121 firme ereditate sono invariate per tipo, gravità, UUID e XY. Stessi progetto, regole e librerie.
- 302 PTH GND comuni a In1/In4. Nessuna delle 494 vie non GND pregresse si allontana dal ritorno più vicino. In mm D3 0,713 e 1,291. D0 lato SoC da 2,206 a 1,768, D1 da 1,504 a 0,850, CMD lato modulo da 2,014 a 1,958. Un contorno per piano, saldi −0,274 e −0,259 mm². D3 sempre riferita salvo i suoi antipad. Per ogni doppietto di potenza si delimitano le due aperture comuni per UUID e dimensioni, tolleranza numerica 2 nm. Cinque proiezioni remote su VBUS_PROTECTED e VCCA_1V8 mostrano differenze inferiori a 0,05 µm² entro gli antipad propri. Per ciascuna la perdita esterna è zero prima e dopo.
- Aree di rame senza piano, in mm² sull'unione dei tratti già sopra altre alimentazioni. C1612 alimentazione 0,6643 → 0,5002 e massa 0,3698 → 0,3674. C2005 alimentazione 0,2486 → 0,2443. +5V_MAIN su F 1,4855 → 1,4691 e In3 0,15487 → 0,15450.
- 41 prove per erosione. Raggi 99 µm sui segnali, 499 su VBAT In3 e +5V_MAIN In3, 399 su VBAT F, 524 sulle dorsali +3V3_PHY, 299 per il secondo foro su F. Residui minimi oltre le regole applicate in µm da Gerber X2 ed Excellon. Piste **3,980** sul ritorno di R524, D3 5,139, CMD 5,000, D0 19,000, D1 16,000. Pista–foro 5,655, anelli e piazzole 4,000, foro–rame estraneo 5,000, fra fori 7,057. Su C515.1 restano 8 µm oltre la guardia di 100 µm dalla propria foratura. Cortili separati di almeno 10 µm sui componenti mossi.

Dalla root con TMPDIR impostata e il commit storico nel registro eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sdio-d3-t26.sh`. Dettagli per UUID in `margini.json`, Y invertita sui dati CAM. Restano da qualificare tempi, rumore, SI/PI, impedenze, maschere e tolleranze di fabbricazione. Il controllo CAD non abilita la produzione.
