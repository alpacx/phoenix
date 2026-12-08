# AON-3V3-FCU-WEST-FEED-MAC

Sul checkpoint LCSC 8718a38e il tratto F.Cu di +3V3_AON fra (2,400; 6,550) e
(4,850; 6,550) mm conserva gli estremi. Due spalle e due raccordi a 45°
collegano la sezione centrale larga 0,35 mm, lunga 1,450 mm, fra
(2,900; 6,650) e (4,350; 6,650) mm. Il rame preesistente era largo 0,20 mm.

La prova con la stessa larghezza e i due vertici centrali a y6,450 mm ha
generato tre violazioni di distanza da VBUS_UVLO. Il DRC ha misurato
0,025 / 0,100 / 0,025 mm contro 0,200 mm richiesti. La posa finale sposta
il tratto centrale di 100 µm verso sud.

Il modello DC a 20 °C con rame esterno da 35 µm stima 6,034 → 4,708 mΩ
sull'intero tratto, inclusi i raccordi (−22,0%). Caduta sotto carico,
transitori e temperatura restano da misurare.

## Riproduzione

Con KiCad 10.0.7 aggiungere `KiCad.app/Contents/MacOS` al PATH ed eseguire
`python3 replay.py /percorso/nuovo` con il Python incluso in KiCad.
Il replay deriva da 2b447a67 e riusa pcbnew, DRC e refill nativi, oltre al
verificatore USB del progetto. Il file generato si trova in
`refill-candidate/phy-joint.kicad_pcb`. Il report versionato conserva
l'hash SHA-256 e le misure del candidato.

Dopo refill e ricarica coincidono le 121 firme DRC per UUID e XY, i
574 gruppi elettrici e le 289 aperture su 189 reti. Il controllo verifica
917 coppie del layout, quattro del selettore USB, la continuità dei cinque
segmenti e i gruppi delle quattro vie GND locali. Il refill dei piani
coincide col padre. In1 e In4 coprono ciascuno 2.121 punti su 2.121 della
sezione allargata. Chiusure candidate 0, chiusure adottate 0.
