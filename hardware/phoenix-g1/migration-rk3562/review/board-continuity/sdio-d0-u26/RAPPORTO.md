# WIFI_D0 da U1.U26 a U25.18

Padre `layout-auto-187-5bd0bb31.json` in `1501ce4b8a4a`, SHA-256 manifest `637a4bf25c0b63741b38bb40aa8cb7ca8f78e322b8442d9a213f427230646b93`, PCB `5bd0bb31164b09a69b2dfcee3a475210c496ff263896268d43d26f31062c13cc`. Candidato `bbf899536931e64c6fb2427a084f751d4ba549892f84ecc96a28ce5d18bf0f50`.

**186 aperture su 162 reti.** D0 raggiunge il modulo attraverso F, In2, In3 e B, con tre PTH 450/200 µm e il ramo R2010 già presente. Lunghezze planari totali in mm con derivazioni, esclusi i barilotti. D0 18,643, D1 da 18,033 a 17,088. Per separare i due percorsi cambiano R2011, C1639, il fanout di WAKE, SCL, la distribuzione locale di potenza e i due nodi SW. +5V_MAIN cresce di 0,054 mm. I rami SW del PHY e del Wi-Fi crescono di 0,262 e 0,074 mm. Nove PTH spostate e quattro nuove, compresa la massa vicina al CMD. Integrati e riserve fissi.

## Riscontri

- Refill e ricarica. Unica fusione dichiarata. 1.023 coppie pregresse più una, 131 controlli locali e 210 di banco, 1.365 in totale. Passano 52 controlli mirati anche sul padre e quattro USB sul combinato. Restano le 121 firme ereditate per tipo, gravità, UUID e XY senza cambiamenti. Progetto, regole e librerie invariati.
- 302 PTH GND comuni a In1/In4. Nessuna delle 491 vie non GND pregresse si allontana dal ritorno più vicino. In mm su D0 **2,206**, 1,418 e 1,145. CMD lato modulo da 2,594 a **2,014**, D1 lato SoC da 2,151 a 1,504. Un contorno per piano, saldi −0,489 e −0,495 mm². D0 e D1 riferiti salvo aperture proprie. Per le due PTH +3V3_PHY controllo dell'apertura comune per UUID entro la finestra locale, tolleranza numerica 2 nm.
- Proiezioni di rame già prive di piano, misurate per unione dei tratti. In mm² da 0,2387 a 0,2169 sul raccordo GND del convertitore, da 1,0159 a 0,9956 e da 3,3661 a 3,3543 sui due passaggi +5V_MAIN di In2 e In3.
- 32 prove di sezione per erosione. Raggi in µm di 99 per D0, D1, SCL e WAKE, 399 e 499 per +5V_MAIN, 499 per VBAT e +3V58_WIFI, 524 per le dorsali +3V3_PHY. Nodo SW del PHY a 774 e 524 prima del lancio da 99 al pad. Residui minimi oltre le regole applicate in µm da Gerber X2 ed Excellon. Piste 5,801 su WIFI_BUCK_SW, D0 9,573, D1 14,815, GND 21,000, VBAT 12,684, pista–foro 5,782, piazzole 16,000, anelli 7,506, fra fori 22,867. Distanza minima fra cortili 82 µm sui componenti mossi.

Dalla root con TMPDIR impostata e il commit storico nel registro eseguire `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sdio-d0-u26.sh`. Dettagli per UUID in `margini.json`, Y invertita sui dati CAM. Restano da migliorare i ritorni sopra 2 mm e da qualificare tempi, rumore dei convertitori, SI/PI, impedenze, maschere e tolleranze di fabbricazione. Il controllo CAD non abilita la produzione.
