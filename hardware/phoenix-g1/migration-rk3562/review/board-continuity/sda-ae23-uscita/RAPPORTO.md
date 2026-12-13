# I2C0_SDA da U1.AE23 a R415, R417 e U10.B1

I quattro pad sono continui. Il nuovo ramo da 0,20 mm aggiunge 11,867 mm su F e In2. Su F il collegamento di espansione U1.AE15 raggiunge direttamente la via per J3. Il percorso si accorcia di 8,494 mm e libera il foro a (47,75 25,075). SDA lo usa e risale davanti a Y2001 a (53,36 24,256). TXD1 passa ora da (50,79 24,12), MDC raggiunge il fronte a (55,268 28,82).

Registro `7fb50d9783ff8530270718f399580a17b518d108`, manifest `layout-auto-171-e0b3e2c9.json` SHA-256 `affe51e6b652761b89ea3fdd76ae02da748ebd4350d893c2b27411c6af27a485`. PCB padre `e0b3e2c91e4af7e4802f15ce1d3763f2c91a93a5dd69c915b20294147fd89bae`. Candidato `9c675e10d204ff384cf07e03ecb14d243c6454ddb8d8a30990b6ba9f702352d2`. Riprodurre dalla root con TMPDIR impostata e il registro in PHOENIX_REGISTRY

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-sda-ae23-uscita.sh

## Verifiche

KiCad 10.0.7, refill e ricarica. **170 aperture su 151 reti**. Un solo accorpamento su 2.008 pad, da 456 a 455 gruppi. Cinque tagli indipendenti ripristinano l'intera partizione precedente. Superate 1.039 coppie pregresse, quella nuova, 675 controlli locali e i quattro del selettore USB. Le 121 firme via_dangling conservano UUID, posizione, tipo e gravità anche sul combinato USB. Invariati progetto, librerie, regole e impostazioni.

- C2004 a (53,735 27,975) e R2003 a (57,98 22,5). Restano i due PTH da 0,60/0,30 mm e il tronco da 1,05 mm di +3V3_PHY. La via della derivazione da 0,20 mm si sposta a (54,472 28,728) con anelli solo su In2 e B. Invariati il percorso di potenza CPU e il convertitore Wi-Fi. Si accorciano i due collegamenti di misura della CPU.
- Sette PTH modificati da 0,45/0,20 mm, tre cambi di rete su siti di foratura esistenti, tre traslazioni e un foro in più. MDC cresce di 2,288 mm. TXD1 e WIFI_CLK si accorciano di 0,182 e 0,170 mm. Erosione continua di 99 µm su SDA, MDC, TXD1, misura e clock Wi-Fi, 38 µm sulle tre uscite di espansione da 76,2 µm, 86 e 120 µm sui ritorni AG15 e AE13–AE14. Ingresso di C2004 da 400 µm con erosione 199 µm.
- Residui minimi in µm sui sei Gerber ed Excellon oltre le regole applicabili. Pista–rame **0** nei passaggi al limite fra le file di Y2001 e presso U10.A4. Pista–foro 2,000, land–rame 6,613, land–foro 21,405, anello–rame 2,228, foro–land 18,077, foro–foro 202,228 e foro–rame 0,499 sui piani riempiti. Anelli radiali 125. Distanza minima tra courtyard 60.

## Ritorni

Restano 303 vie comuni e un poligono di massa per piano. In1 perde 0,799 e recupera 0,768 mm², In4 perde 0,744 e recupera 0,751 mm². Nessuna scopertura fuori dagli antipad propri sui segnali modificati o sulle proiezioni interessate da perdita di massa. Su B, sopra la separazione preesistente di +3V3_SYS, l'area senza riferimento sotto land e piste di C2004 scende da 0,354 a 0,319 mm² sull'alimentazione e da 0,272 a 0,263 mm² sulla massa.

Distanze alle vie comuni in mm. SDA 0,677 e 1,636, TXD1 0,843 e 1,140, MDC 0,664 e +3V3_PHY 0,899. Solo WIFI_LPO aumenta tra le vie conservate, da 1,936 a 2,185. Restano da qualificare tolleranze CAM e montaggio, carico del bus, accoppiamento con Y2001, ritorni, temporizzazione Ethernet e Wi-Fi e risposta degli alimentatori.
