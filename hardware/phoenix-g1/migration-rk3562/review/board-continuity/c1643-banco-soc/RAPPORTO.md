# C1643 al banco analogico del SoC

C1643 da 100 nF raggiunge U1.1K14 attraverso la via VDDA_0V9 a (46,666; 21,066) mm. Il ramo di alimentazione da 0,30 mm misura 0,455 mm; il ritorno dedicato da 0,30 mm misura 0,982 mm e termina sulla PTH GND a (45,198; 21,077) mm. Il diametro della via di alimentazione permette anche il contatto fra corona e land. Invertendo la sola posa di C1643 con i suoi due rami si recuperano le partizioni elettriche del padre.

C1634 da 1 µF condivide la stessa via di alimentazione, con un ramo da 0,490 mm e un ritorno dedicato da 0,595 mm. C1641 conserva il collegamento +3V3_IO a C1639 con una pista da 0,50 mm lunga 1,663 mm e due raccordi GND da 0,50 e 0,30 mm. Il banco analogico resta da alimentare da U4.21.

| Controllo CAD | Risultato |
|---|---|
| Aperture del padre e del candidato | 250 → 249 su 179 reti |
| Continuità dopo refill e reload | 960 coppie pregresse, C1643.1–U1.1K14, controlli locali e cinque controlli sul banco |
| DRC e selettore | 121 firme coincidenti per oggetto e posizione, quattro coppie USB verificate sul combinato |
| Piani e forature | Stessi poligoni GND su In1 e In4, stessi fori PTH e NPTH. I ritorni hanno copertura piena. Le due piste VDDA attraversano soltanto l’antipad della via di partenza, rispettivamente per 0,137494 e 0,137540 mm² |
| Margine di isolamento delle sette piste, sul Gerber | Minimo 149,575 µm oltre i 200 µm prescritti, sul raccordo +3V3_IO |
| Land mobili | Margine nativo minimo verso rame estraneo circa 95,8 µm oltre i 200 µm. Il minimo foro–land è 176,958 µm sulla stessa rete, con 76,958 µm residui |
| Courtyard | Minimo 11,098 µm fra i contorni di C1634 e C1643. Fra C1641 e C1643 rimangono 22,769 µm |

Queste sono misure nominali CAD. La riposa richiede verifica delle tolleranze di montaggio e di rilavorazione. Impedenza del bypass e prestazioni della scheda restano da qualificare.

Padre ufficiale `layout-auto-250-2f0e9e13.json`, commit `0ee179b92d4e475220c751a7e92e5b0d0d57cfd5`. SHA-256 del candidato `a581b8c35cf76afe600a4e2aff4021ae4b101c3bbbd2dad47a0a10e4b119ad9a`. [Rame e margini](rame.json) · [Ritorni](ritorni.json) · [Differenze DRC per oggetto](drc-delta.json) · [Riproduzione dal padre](../replay-c1643-banco-soc.sh)
