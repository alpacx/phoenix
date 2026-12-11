# TXD2 dal SoC alla terminazione R503

U1.AB3 raggiunge R503.1. Il PCB ricaricato passa da 247 a **246 aperture su 177 reti**. La partizione di tutti i pad cambia per questa sola fusione. Il DRC conserva le 121 firme per oggetto e coordinate. Sono verificate 964 coppie di layout, i controlli locali e di banco ereditati e le quattro coppie del selettore USB. Padre ufficiale `layout-auto-247-442f6db1.json` in `428b7cc199c6`. SHA-256 del candidato `5a5d580c6a8640c76047610f150a2cbfcbf0707e468e8c08213569e12e154d39`.

Il percorso ETH_TXD2 comprende 6,339 mm di piste da 0,20 mm su F.Cu e In2, con due PTH da 0,45/0,20 mm. Entrambi gli strati hanno lo stesso riferimento In1. L'area senza riferimento fuori dalle due aperture locali entro 0,45 mm dal centro è zero nel modello poligonale. Le vie GND comuni a In1/In4 più vicine alle due transizioni distano 0,677 e 3,576 mm. La riposa di R502 e R503 conserva i terminali lato PHY liberi. LCD_DC conserva la geometria del padre.

| Verifica nominale | Margine o variazione |
|---|---:|
| Foro presso AB3 verso il land estraneo più vicino, requisito 250 µm | +8,669 µm su F.Cu |
| Foro presso R503 verso rame estraneo, requisito 250 µm | +1,376 µm su In3 |
| Foro verso il land R503.1 della stessa rete, requisito 100 µm | +70 µm |
| Pista ETH_TXD2 verso rame estraneo, requisito 200 µm | +15,685 µm |
| Pista +3V3_IO verso rame estraneo, requisito 200 µm | +1,734 µm |
| Distanza tra courtyard di R503 e R501 | 80 µm |
| Distanza tra courtyard di R502 e R1503 | 110 µm |

Le deviazioni preservano le larghezze di 0,50 mm per GND sul retro, 0,60 mm per VDD_GPU e 0,20 mm per +3V3_IO. Sul tratto sostituito la lunghezza +3V3_IO aumenta di 1,717 mm, con area senza riferimento invariata a 0,100284 mm². L'area senza riferimento sul ramo GPU passa da 0,485426 a 0,361437 mm². GND resta coperto su tutta la deviazione. Le aperture sottraggono 0,776330 mm² a In1 e 0,708947 mm² a In4. Su In1 la perdita interessa soltanto il rame TXD2. Su In4 si misurano intersezioni di 1,10×10⁻⁸ mm² con USB_CC1 e 9,51×10⁻⁹ mm² con LCD_SCLK.

Il percorso da R503.2 al PHY resta aperto. Il timing del gruppo RGMII, l'impedenza, la risposta dei rail sotto carico e le tolleranze CAM richiedono qualifica.

[Margini per oggetto](margini.json) · [Confronto DRC](drc-delta.json) · [Verifiche](verifica.json) · [Replay](../replay-txd2-r503.sh)
