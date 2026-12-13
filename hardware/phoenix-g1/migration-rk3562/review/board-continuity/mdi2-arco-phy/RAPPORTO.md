# MDI2 sul lato sud della riserva H8105

**154 → 152 aperture, 140 → 138 reti aperte.** PCB SHA-256 `c0b71a5d3e9dc0749fc266d9b8effdb5b3520a7cd45048d8f2325583e7aff634`. Padre `378c575482ff132c0cdf08286541882883905e04625e1c78635600e45286014c` adottato in `23da10a88fbfc349f9040548fe8fe41ecd812ff3`. Manifest `layout-auto-154-378c5754.json` SHA-256 `79e74396d071a90e6c1c12015015a6a9c5d7f193d8e67e80e84f928b65d6dd5c`.

Replay dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi2-arco-phy.sh

## Geometria

C512 ruota sul fronte. Entrambe le vie da 0,60/0,30 di U5.3, quelle di U5.8, i tronchi da 1,55 mm e l'intera MDI3 restano fissi. Le due piste da 0,20 mm attraversano la zona sotto C513 su In2, percorrono il lato sud di H8105 e risalgono a ovest di SHIELD1. Ogni linea ha una transizione F–In2 e una In2–B. La curva N sul retro viene accorciata di 0,360609 mm tra J2.P6 e U23.2. Distanze fra centri sui percorsi ricaricati in mm, senza profondità dei fori.

| Tratto | P · U5.6, U23.1, J2.P5 | N · U5.7, U23.2, J2.P6 |
|---|---:|---:|
| Fronte | 2,783823 | 3,605366 |
| In2 | 28,427958 | 27,606415 |
| Derivazione verso U23 | 2,675833 | 2,675833 |
| J2 verso U23 | 9,315929 | 9,315930 |
| U5 verso J2 | 37,851877 | 37,851877 |
| U5 verso U23 | 33,887613 | 33,887613 |

Lo scarto geometrico complessivo è sotto 0,000002 mm. I circa 0,822 mm in più di N sul fronte vengono compensati su In2 di P. Le velocità di propagazione sui due strati, gli stub delle vie, l'accoppiamento, il ritardo, la protezione ESD e l'impedenza restano da qualificare. Raccordi di servizio ricalcolati per PHY_CFG_LDO1, alimentazioni PHY, I2C0, EXP_I2C_SDA, PMIC_INT_N e PMIC_SDA. Quest'ultima cresce di 1,451 mm. U4.7 rimane separato dal ramo già collegato R413.2–U1.AF22. Regole, librerie, riserve e impostazioni invariate.

## Controlli e margini residui

- 1.056 coppie ereditate, due nuove, 973 controlli locali e quattro USB. 2.008 pad, 439 → 437 gruppi. Le sole unioni sono le due terne MDI2. Quattro prove di taglio doppio e due prove per singola polarità. Nessuna variazione delle 121 firme via_dangling per UUID e posizione. Confronti nativi e con selettore alternativo.
- In1 e In4 con un solo contorno ciascuno, 2,115097 mm² sottratti e 0,557478 recuperati per piano. Tutte le 20 intersezioni con la perdita ricadono negli antipad propri. Nessuna scopertura residua sulle modifiche e su entrambe le coppie MDI2 e MDI3 anche con selettore. Per i pin di J2 il ritaglio è limitato al pad metallizzato della rete dilatato di 0,200510 mm. Corrispondenza dei fori col singolo utensile Excellon entro la sua risoluzione di 1 µm.
- 313 → 315 vie di massa comuni. Le nuove vie dei segnali vedono massa entro 1,159 e 1,182 mm presso U5, 1,354 e 1,758 presso U23. Cinque distanze pregresse aumentano in mm. +1V0_PHY passa da 1,507 a 1,663, da 1,466 a 1,628 e da 0,739 a 1,008. PHY_CFG_LDO1 da 1,237 a 1,499 e WIFI_HOST_WAKE da 1,581 a 1,691. Questi sono controlli geometrici. Necessaria verifica dei ritorni elettrici, della corrente, della temperatura e delle tolleranze CAM.
- Oltre i 200 µm di isolamento, residuo nullo al passo di U5. Tra le altre piste modificate il primo valore positivo è 9,344 µm su PMIC_SDA. Residui minimi verso fori estranei sulle tracce MDI2 pari a 105 µm su P e 93,058 su N. Anelli nominali ≥125 µm, residuo di circa 0,499 µm sui piani. Minimo tra fori 230,661 µm oltre regola. Restano 30,743 µm oltre i 100 dal pad di massa C512.2 e 360 µm tra i courtyard C512 e C520. Distanza in eccesso al cerchio conservativo H8105 di raggio 2,711 mm pari a 10,356 µm su P e 434,620 su N. Raggio di erosione 99 µm su ciascuno dei sei tratti della coppia. Misure per UUID, strato e transizione in margini.json.
