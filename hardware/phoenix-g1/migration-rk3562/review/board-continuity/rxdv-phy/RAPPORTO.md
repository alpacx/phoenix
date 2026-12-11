# RXDV del PHY fino a R511 e R523

U5.26 raggiunge R511.2 e lo strap R523.1. Il PCB ricaricato passa da 248 a 247 aperture e da 179 a 178 reti aperte. Le partizioni dei pad differiscono per la sola fusione dichiarata. Il confronto conserva le 121 firme di violazione per oggetto. Passano 963 coppie di layout, i controlli locali e le quattro coppie del selettore USB. Padre ufficiale `layout-auto-248-edbc1740.json`. SHA-256 del candidato `442f6db16af78f26b6e1f255da0ede8fbb1ce81b4f3651729ff2e95e2d6f0290`.

RXDV usa il sito precedente del clock. R511/R512 e R522/R523 scambiano posizione sul retro. Lo spostamento di R512 richiede di avvicinare L2001 e C2003. Sul ramo Wi-Fi le piste modificate mantengono 0,50 mm sul nodo di commutazione e 0,60 mm in uscita. Le rispettive lunghezze totali posteriori diminuiscono di 0,145 e 0,209 mm. La dorsale PHY conserva 1,05 mm nei tratti deviati. Il rame complessivo +3V3_PHY aumenta di 1,257 mm sul fronte e di 0,679 mm su In2.

La nuova posa di C517 permette una via GND comune a 0,669 mm dal clock e 1,040 mm da RXDV. Sul padre il ritorno del clock distava 1,363 mm. Il confronto con i piani riempiti trova copertura completa sotto le piste dei due segnali fuori dal raggio di 0,45 mm della rispettiva via. La nuova apertura interessa anche 0,000000002348 mm² dell'ombra di RXD1 su In1 nel modello poligonale.

| Misura nominale | Margine residuo |
|---|---:|
| Isolamento rame dei due lanci RGMII rispetto a 0,200 mm | 0 µm nel punto più stretto |
| Isolamento minimo dei tratti modificati +3V3_PHY rispetto a 0,200 mm | 8,801 µm |
| Foro del ritorno GND rispetto al land di C517.2, minimo 0,100 mm | 29,950 µm |
| Foro del ritorno GND rispetto al rame estraneo, minimo 0,250 mm sui quattro strati di routing | 34,538 µm |
| Courtyard R511–R522 | 10 µm |
| Courtyard C517–R524 | 29,368 µm |

I lati carico di R511 e R512 verso il SoC restano aperti. La temporizzazione RGMII, il campionamento degli strap, la risposta dei convertitori e i margini di fabbricazione restano da qualificare.

[Misure per oggetto](rame.json) · [Ritorni](ritorni.json) · [Differenze DRC](drc-delta.json) · [Verifica](verifica.json) · [Replay](../replay-rxdv-phy.sh)
