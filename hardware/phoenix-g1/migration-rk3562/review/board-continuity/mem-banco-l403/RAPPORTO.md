# Alimentazione a 1,1 V del banco U1 da L403.2

Le dieci ball U1.1D6, U1.1D11 e U1.1E3–1E10 raggiungono L403.2. Dal padre adottato a 231 aperture, la discesa su 1E6 riutilizza il varco guadagnato deviando VDD_GPU su In2. Il nuovo passaggio accanto a LCD_CS_N su In3 richiede anche lo spostamento del ramo +3V3_IO su In2. Entrambi conservano strato, larghezza ed estremi. Due PTH da 0,45/0,20 mm collegano il lancio su F.Cu, la dorsale In3 e il raccordo posteriore. Il rame aggiunto sulla rete misura 0,439 mm a 0,240 mm sul fronte, 15,748 mm a 0,350 mm su In3 e 5,401 mm a 0,350 mm sul retro. [Geometria](../transfer-l403.json)

Il replay parte da layout-auto-231-0381591e.json in 649be1f455bc66b2b92a84c291d57fed6e39eb1f. La ricarica conferma la sola fusione tra il banco e il rail, 230 aperture su 172 reti, 980 coppie cumulative, 170 controlli locali e di banco e quattro USB. Le 121 firme DRC coincidono per UUID e coordinate. Restano aperte altre ball sulla stessa alimentazione. [Verifica](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json)

| Misura sul rame ricaricato | Margine o risultato |
| --- | ---: |
| Pista–rame estraneo | +7,070 µm |
| Pista–foro estraneo | +90,000 µm |
| Foro–land, minimo sulle due PTH | +23,281 µm |
| Foro–foro, minimo sulle due PTH | +935,929 µm |
| Corona nominale oltre il minimo di 0,100 mm | +25 µm |
| Distanze delle due PTH dal ritorno comune più vicino | 1,386 e 1,641 mm |

Ogni piano perde 1,1441 mm² in corrispondenza delle aperture. Su In1 la perdita interessa soltanto il rame del rail e GND, su In4 il solo rail. Tutte le piste modificate hanno riferimento fuori dagli antipad della propria rete. Le distanze delle vie preesistenti dal ritorno comune non aumentano. Caduta di tensione al carico, risposta transitoria e temperatura devono ancora essere qualificate. [Gerber, forature e margini per oggetto](margini.json)

SHA-256 del PCB e216a86508c7c53af3125a1773cd7c37ad2811ad4710766f1b75699d41bedb28. [Replay dal padre ufficiale](../replay-mem-banco-l403.sh)
