# Alimentazione U2.F8 da L403.2

F8 raggiunge il tronco di In2 con un lancio da 0,20 mm e una PTH da 0,45/0,20 mm centrata a (30,895 / 5,240) mm. C2306 si sposta verso ovest di 0,30 mm e verso nord di 0,13 mm. I rami posteriori a 1,8 V mantengono 0,50 mm. Sul fronte D9 termina su E8, che raggiunge la via GND a (29,52 / 4,30) mm. G8 mantiene il proprio ritorno a (29,52 / 5,80) mm. La precedente connessione frontale aggiuntiva fra i due rami viene rimossa.

Padre ufficiale `290ac0464533d3db3e51f65633bfb3f18f4c6f26`, manifest `layout-auto-229-e05fc6df.json`. Dopo refill, reload e replay, la sola fusione F8–L403.2 porta a 228 aperture su 172 reti. Passano 982 coppie cumulative, 180 controlli locali e di banco e quattro USB. Le 121 firme DRC coincidono per oggetto e posizione. SHA-256 `fb0b331adae5e7a12142e8a7bb635c5d8d4ad50911398f2e52fecc1b2ed10127`. [Verifica](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json)

| Misura | Margine residuo |
| --- | ---: |
| Pista–rame estraneo | +9,635 µm |
| Pista–foro estraneo | +17,039 µm |
| Foro della nuova PTH–land | +6,721 µm |
| Nuova PTH–altro foro | +268,766 µm |
| Corona nominale oltre 0,100 mm | +25 µm |
| Land di C2306–rame estraneo | +16,046 µm |
| Land di C2306–foro | +40,801 µm |

La PTH dista 1,485 mm dalla via GND comune più vicina. Le distanze delle vie pregresse dal ritorno comune si conservano. Il contatto frontale fino alla via GND resta continuo dopo erosione uniforme di 138 µm su E8, 99 µm su D9 e 142 µm su G8 (149, 99, 144 sul padre). La perdita di riferimento è 0,591855 mm² su ciascun piano. Su In1 interessa solo rame a 1,1 V e GND. Le piste modificate conservano il riferimento fuori dagli antipad propri. I land di C2306 sono interamente riferiti. Le due finestre frontali riservate conservano il rame e il riferimento. Le misure sono geometriche. Restano aperte la qualifica CAM e la caratterizzazione elettrica del banco. [Margini, Gerber e forature](margini.json)
