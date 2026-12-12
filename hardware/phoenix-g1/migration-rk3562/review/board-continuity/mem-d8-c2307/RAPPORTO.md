# D8 al rail di L403.2

U2.D8 raggiunge il tronco a 1,1 V su In2 con un lancio da 0,20 mm e una PTH da 0,45/0,20 mm a (30,910 / 3,900) mm. C2307 si sposta di 0,180 mm a ovest e 0,120 mm a nord. Il ramo C2306–C2307 resta largo 0,50 mm e l’ingresso di C2307 mantiene 0,60 mm. Il ritorno frontale di U2.C8 resta largo 0,30 mm. I fori preesistenti restano fissi. [Geometria](../d8-feed.json)

Il replay parte da `45f005ef4cdf16f3213a4f3ca6fb3ba6a35e368c`, manifest `layout-auto-230-e216a865.json`. Dopo refill e reload, la sola fusione tra gruppi di pad porta da 230 a 229 aperture su 172 reti. Passano 981 coppie cumulative, 175 controlli locali e di banco e quattro USB. Le 121 firme di violazione coincidono per UUID e coordinate. SHA-256 `e05fc6df62b2ea8879ed3ef309042cad81766310dff65addab55c43ccc646f51`. [Verifica](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json)

| Misura geometrica | Margine residuo |
| --- | ---: |
| Pista–rame estraneo | +6,504 µm |
| Pista–foro estraneo | +7,765 µm |
| Foro della nuova PTH–land | +14,514 µm |
| Nuova PTH–altro foro | +247,209 µm |
| Corona nominale oltre 0,100 mm | +25,000 µm |
| Land di C2307–foro | +21,927 µm |

La PTH dista 1,446 mm dalla via GND comune più vicina. Le distanze delle vie pregresse dal ritorno comune si conservano. Il raccordo di C8 conserva il contatto fra centro del land e ramo fisso dopo erosione uniforme di 136 µm per bordo, contro 144 µm sul padre. I piani perdono 0,558697 mm² ciascuno. La proiezione della perdita su In1 interessa il rail e 0,009737 mm² del land GND C8. Le piste modificate conservano il riferimento fuori dagli antipad propri. I due land di C2307 sono interamente riferiti. Restano aperte la qualifica CAM e la misura dell’impedenza di alimentazione e del transitorio al carico. [Gerber, forature, ritorni e finestre riservate](margini.json)
