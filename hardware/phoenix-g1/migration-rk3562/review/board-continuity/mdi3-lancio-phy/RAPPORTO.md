# MDI3 dal PHY alla presa RJ45

**156 → 154 aperture, 142 → 140 reti aperte.** PCB SHA-256 `378c575482ff132c0cdf08286541882883905e04625e1c78635600e45286014c`. Padre `946af05f69fcf1a1b613f446cdcfd72e9685ee4ef09b6f5f09bcdd551ac60632` adottato in `08b054b8694afd0cd6e7fb05b5638a267145ef0d`. Manifest `layout-auto-156-946af05f.json`, SHA-256 `5cd7923a4845c87ffc2bcc441c3ef123ef3385a75a0ed115a803dcbb5bc3b0f4`.

Riproduzione dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi3-lancio-phy.sh

## Geometria

MDI3 passa a sud della riserva H8105, poi sale tra la vite, i pull-up e lo schermo. Tracce da 0,20 mm sul fronte, una transizione per polarità e prosecuzione sul retro. Il raccordo di U23.4 riposa di 197,878 µm in verticale per pareggiare le derivazioni lasciando invariate le lunghezze totali dal jack alle protezioni. I valori sono distanze fra centri in mm calcolate sui segmenti ricaricati, esclusa la profondità della transizione.

| Percorso | P · U5.9, U23.4, J2.P8 | N · U5.10, U23.5, J2.P9 |
|---|---:|---:|
| PHY fino alla via | 27,052545 | 27,052544 |
| Via fino alla protezione | 1,345513 | 1,345513 |
| PHY fino al jack | 40,644910 | 40,644911 |
| Jack fino alla protezione | 14,937877 | 14,937880 |
| Via di segnale alla massa più vicina | 0,893292 | 0,997108 |

C513 passa sul retro. Conservate le due vie da 0,60/0,30 e le dorsali +1V0_PHY da 1,55 su B e In3. La via comune di C512 e C522 si sposta verso i due condensatori. R529 si sposta a est, C501 dietro R515 e C531 nella finestra aperta dal partitore DDR. Il rame complessivo di PHY_RESET_N scende da 35,394 a 17,297 mm e quello di ETH_CENTER_TAP da 12,512 a 5,092 mm. I2C0_SCL cresce di 0,146 mm, I2C0_SDA di 0,063, CHASSIS di 0,258 conservando 0,40 mm su In3. Deviati anche il ramo +3V3_PHY e PHY_CFG_LDO1. Dettagli per UUID e coordinate in margini.json.

## Controlli

- Ricarica nativa e selettore alternativo, 1.054 coppie precedenti, due nuove, 958 controlli locali e quattro USB. 2.008 pad, 441 → 439 gruppi. Le sole unioni sono le due terne indicate. Quattro tagli doppi ripristinano la partizione precedente e due tagli singoli riaprono solo la polarità scelta. Le 121 firme via_dangling rimangono identiche per oggetto e posizione. Regole, impostazioni, librerie e riserve meccaniche invariate.
- 312 → 313 vie di massa comuni, nessuna precedente transizione peggiorata. Nuova via GND a (78,135 · 23,53). Su ciascun piano di ritorno vengono sottratti 2,794015 mm² e recuperati 1,766529 mm². In1 e In4 restano connessi. Tutte le 26 intersezioni con la perdita restano entro gli antipad propri. Sul nativo e sul selettore nessuna proiezione scoperta fuori dagli antipad propri sotto le piste e i pad modificati o lungo l'intera MDI3. Per J2 si considera solo il singolo pad metallizzato della rete, dilatato di 0,200510 mm. Il foro nominale da 0,90998 mm è associato in modo univoco all'utensile Excellon da 0,910 mm per centro e diametro.
- Erosione del rame continua fino a 99 µm su entrambi i lati di MDI3. Margine rispetto al cerchio conservativo H8105 di raggio 2,711 mm pari a 88,138 µm su N e 512,402 su P. Minimo tra courtyard 180 µm. Residui sulle piste Gerber oltre i 200 µm di isolamento pari a zero al passo di U5, 0,125 µm vicino a U5.8, 1,041 µm verso GND sul fronte, 1,034 µm su I2C0_SDA. Minimo verso fori estranei 47 µm sullo schermo e 95,179 µm su MDI3. Anelli nominali ≥125 µm, residuo verso i piani da circa 0,499 µm. Sulla via di C512 restano 41,124 µm oltre i 100 richiesti rispetto al pad. Dettaglio completo per strato e foro nei risultati.
- Non qualificati impedenza, conversione di modo, accoppiamento della compensazione, ritardo elettrico, risposta ESD dei rami, rumore sui regolatori, corrente, temperatura e tolleranze CAM. Restano aperti i lanci PHY di MDI0, MDI1 e MDI2.
