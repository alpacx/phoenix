# Alimentazione di U2.U5 e U2.U8 da W8

Il replay dalla root con TMPDIR impostata e bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mem-w8-u8.sh ricostruisce entrambi i passaggi dal padre layout-auto-223-a1b4965d.json in d802f81142776e04c5faea6c72c4440b9a9009b8. Il ponte U5–U8 lungo 2,694 mm precede il ramo da U8 alla pista di W8 lungo 1,476 mm. Entrambi sono larghi 0,20 mm su F.Cu. Il ramo comune alimenta due sfere. Per il percorso completo di 4,170 mm la resistenza delle sole piste è stimata in 10,3 mΩ con rame ideale da 35 µm a 20 °C. Restano da qualificare ripartizione delle correnti, transitori, impedenza dei ritorni, SI e CAM.

I raccordi GND di T5 e T8 passano da 0,30 a 0,25 mm per 0,615 e 1,391 mm. Il ritorno di V8 e W9 passa alla PTH GND da 0,45/0,20 mm traslata da (30,650 / 12,750) a (31,600 / 13,550) mm. Il nuovo sito resta a sud della riserva T9. Nessun segnale DDR o passivo spostato. Nessuna perdita di piano su In1 e In4. Nessun aumento della distanza dal ritorno comune più vicino per le 479 vie di alimentazione e segnale. Tutti i dodici tratti finali aggiunti o modificati conservano il riferimento.

I [margini residui Gerber ed Excellon](margini.json) sono almeno 15,627 µm fra piste e rame estraneo, 41,146 µm fra pista e foro estraneo, 8,974 µm fra anello e rame estraneo, 15,388 µm fra foro e land e 200 µm fra fori.

Dopo refill e ricarica le uniche fusioni sono U8–U5 e U8–L403.2. Restano 221 aperture su 172 reti. Passano [989 coppie cumulative e 204 controlli aggiuntivi](verifica.json), inclusi T5, T8, V8 e W9 verso U4.69. Il [delta DRC per oggetto](drc-delta.json) è nullo sulle 121 firme anche con le [quattro coppie USB](selector.json). Progetto, regole e tabella delle librerie invariati.
