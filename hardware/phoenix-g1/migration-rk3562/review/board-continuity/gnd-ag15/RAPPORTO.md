# Ritorno di U1.AG15

Sul padre ufficiale a 252 aperture, tre piste F.Cu da 0,20 mm collegano AG15 alla via di massa a (43,150; 28,500) mm. Il raccordo misura 2,152 mm ed è riferito a In1 lungo tutta la sua superficie. La via raggiunge anche In4. Il taglio del segmento centrale ripristina le partizioni del padre. Il rame ricaricato conta **251 aperture su 179 reti**, 959 coppie verificate, 123 controlli locali, quattro controlli USB e le 121 firme DRC pregresse. SHA-256 `7dcd3e91116eba92cf3d9a4d80fca8ed5e37662a4f7ad0f661af9333fb4a03b0`.

Le due vie SPI CLK e I²C SCL passano da 0,60/0,30 a 0,45/0,20 mm. Sul rame esportato il margine minimo delle piste modificate è 5,100 µm. Gli anelli conservano almeno 10,877 µm oltre la distanza generale di 200 µm. Fra foro e piano restano almeno 75,499 µm oltre i 250 µm richiesti. Il foro più vicino a un land dista 370,399 µm dal rame. Il contatto del nuovo ritorno supera la prova di erosione fino a 100 µm sulla geometria nominale.

Le due vie distano rispettivamente 1,320 e 1,820 mm dalla via di massa servita. La lunghezza totale su F.Cu e In3 aumenta di 0,090 mm per SPI CLK e diminuisce di 0,227 mm per SCL. Per entrambi diminuisce la superficie totale senza riferimento su ciascuno dei due strati. La perdita locale di riferimento su +1V1_LPDDR4 è 0,033 µm². Le misure sono geometriche. Le tolleranze CAM e le prestazioni elettriche restano da qualificare.

[Margini su Gerber ed Excellon](rame.json) · [Piani per oggetto](ritorni.json) · [Delta DRC](drc-delta.json) · [Replay](../replay-gnd-ag15.sh)
