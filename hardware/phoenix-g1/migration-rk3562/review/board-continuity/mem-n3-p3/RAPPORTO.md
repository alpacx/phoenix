# N3 al banco di L403.2

Due segmenti frontali da 0,20 mm collegano U2.N3 alla PTH esistente a (27,412 / 8,350) mm del ramo U2.K3. Il raccordo passa per (27,280 / 9,610) mm. Il ritorno di U2.P3 passa da U2.N4 con un segmento da 0,30 mm e raggiunge la PTH GND a (28,870 / 9,005) mm. Cambia il percorso della corrente di ritorno di P3. Tutte le forature e il rame dei piani In1 e In4 restano identici. [Geometria](../n3-recipe.json)

Padre ufficiale `7aa728a7f0523d74428e41c0cf7377b3e64d2206`, manifest `layout-auto-228-fb0b331a.json`, PCB `fb0b331adae5e7a12142e8a7bb635c5d8d4ad50911398f2e52fecc1b2ed10127`. Il refill e la ricarica confermano la sola fusione tra N3 e il banco. Restano 227 aperture su 172 reti. Passano 983 coppie cumulative, 184 controlli locali e di banco e quattro USB. Le 121 firme di violazione coincidono per UUID e posizione. SHA-256 `67d8bed3acfc5ba0d3df70cbd98ba833ec43c8c4fbfcf9169dac700d611207e1`. [Verifica](verifica.json) · [Delta DRC](drc-delta.json) · [USB](selector.json)

| Misura geometrica | Margine residuo |
| --- | ---: |
| Pista–rame estraneo | +13,920 µm |
| Pista–foro estraneo | +15,388 µm |
| Erosione uniforme ammessa dal contatto P3 fino alla via GND | 148 µm per bordo, contro 99 µm sul padre |
| Erosione uniforme ammessa dal contatto N4 fino alla via GND | 148 µm per bordo, contro 144 µm sul padre |

Le piste aggiunte hanno riferimento continuo fuori dagli antipad propri. I conduttori dei segnali DDR conservano la geometria. La verifica riguarda la continuità in rame e le distanze geometriche. Impedenza del banco e risposta al transitorio restano da caratterizzare. [Margini, Gerber e forature](margini.json)
