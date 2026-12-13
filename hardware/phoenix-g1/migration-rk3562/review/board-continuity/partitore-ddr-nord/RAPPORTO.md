# Partitore DDR e spazio di uscita davanti a J2

**Una giunzione chiusa.** 157 → 156 aperture, 142 reti ancora aperte. PCB `946af05f69fcf1a1b613f446cdcfd72e9685ee4ef09b6f5f09bcdd551ac60632`. Padre `ea78e7138076a85fae212d90a9c4d5eba1510b8074250b9c4c63b1c81a9ed879` in `9371a3d939b5b59a66c01ec685c7acac08098fc2`, manifest `layout-auto-157-ea78e713.json` SHA-256 `fab58794bccdd96dfd7a08c7f83a3829d13a37095361ae07c4efe2dd962cd2f6`.

Replay dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-partitore-ddr-nord.sh

R432 passa da (73 · 30,5) a (80,46 · 6,25), ruotato di 180° sul fronte. Libera il passaggio a sud di J2 per le coppie MDI. R431.1 conserva il prelievo da +1V1_LPDDR4, inclusi pista e foro. R431.2 arriva a R432.1 con 4,832828 mm di rame da 0,20 mm su F.Cu, senza cambiare strato. Il percorso a nord di R431 entrava nella zona riservata di H8102 con due tratti e perdeva riferimento. Il percorso verificato passa a sud, con 0,570 mm nominali dal pad di commutazione L404.1. R432.2 arriva alla nuova via di massa (79,635 · 5,26) con 0,990 mm di pista da 0,30. La vecchia via resta collegata a entrambi i piani accanto a J2.

**Il feedback fino a U4.27 resta aperto.** Il gruppo nuovo comprende solo R431.2 e R432.1. Il percorso del futuro ritorno al PMIC, la vicinanza al nodo di commutazione, il rumore differenziale delle masse e la stabilità del regolatore richiedono verifica. Conservati C463, L1001, U25 e le geometrie già presenti, tranne il precedente raccordo di massa dedicato di R432.

## Verifiche e margini

- Ricarica nativa e selettore alternativo, 1.053 coppie ereditate, una nuova, 904 controlli locali e quattro USB. 2.008 pad, 442 → 441 gruppi. Due interruzioni indipendenti ripristinano la partizione precedente. Un terzo taglio isola R432.2. Le 121 firme via_dangling restano identiche per oggetto e coordinate. Delta dei marcatori, regole, impostazioni, hash e misure in drc-delta.json, verifica.json e margini.json.
- In1 e In4 con un contorno ciascuno, guadagno e perdita di superficie nulli. 311 → 312 vie di massa comuni, nessuna transizione si allontana dal ritorno più vicino. Nessuna proiezione scoperta fuori dagli antipad propri sui due layout, compresa la presa preesistente. I raggi di erosione misurati sono 99 µm sul partitore e sul prelievo e 149 µm sul nuovo raccordo di massa.
- Residui su Gerber ed Excellon in µm, oltre le distanze richieste. Minimo tra piste e rame estraneo 105, tra pad spostati e rame estraneo 187,927, verso fori estranei 180. Nuovo foro da 200 con anello nominale da 125, margine foro–rame estraneo 168,324, foro–pad 315 e tra fori 1.660,052. Margine di courtyard da H8102 pari a 294,964 µm. Nessun cambio a progetto, librerie o regole. Qualifica elettrica, meccanica e CAM ancora da effettuare.
