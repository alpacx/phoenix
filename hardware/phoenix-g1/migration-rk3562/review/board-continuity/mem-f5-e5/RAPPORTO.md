# F5 al banco tramite la via di F8

Il percorso frontale da 0,20 mm collega F5 alla PTH di F8 a (30,895 / 5,240) mm. Il raccordo di D4 termina sul land E5 a (28,900 / 4,875) mm. Il gomito del ritorno di G5 passa a (29,200 / 6,005) mm. Le vie rimangono nelle sedi dell’intermedio W8. È stato confrontato il rame cambiato nelle finestre B5–D5, G9 e T9. L’area di intersezione è zero. [Geometria](../f5-final.json)

Il replay parte dal padre ufficiale `8f6f80eb021cbbe4e944ebce249da983ef957d1d`, manifest `layout-auto-227-67d8bed3.json`, e applica in ordine W8 e F5. Le due fusioni collegano W5–W8 e F5 al regolatore. Il PCB ricaricato conta **225 aperture su 172 reti**. Passano 985 coppie cumulative, 196 controlli locali e di banco e quattro USB. Le 121 firme di violazione coincidono per UUID e posizione sul padre e sul cumulativo. SHA-256 `d40686dd47c5fa8a10dc38b3f132703d84f5396752cf7017c2bd3d58617d9b1c`. [Verifica](verifica.json) · [Delta DRC cumulativo](drc-delta.json) · [USB](selector.json)

| Misura geometrica del passo F5 | Margine residuo |
| --- | ---: |
| Pista–rame estraneo | +5,094 µm |
| Pista–foro estraneo | +17,039 µm |
| Erosione uniforme del contatto verso la via GND | D4 99 µm, E5 149 µm, G5 141 µm per bordo |

D4 ed E5 mantengono lo stesso contatto dell’intermedio. G5 passa da 144 a 141 µm per bordo. Piani e forature sono identici all’intermedio e le piste conservano il riferimento fuori dagli antipad propri. Per il passo W8 il margine minimo pista–rame è +7,609 µm e il minimo foro spostato–land è +15 µm. Le misure sono geometriche. Qualifica CAM e risposta elettrica del banco restano aperte. [Margini F5](margini.json) · [Margini W8](../mem-w8-y5-y8/RAPPORTO.md)
