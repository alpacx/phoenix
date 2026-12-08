# AON-3V3-FCU-SW-RISE-MAC

Sul checkpoint LCSC `8718a38e`, il segmento +3V3_AON F.Cu
`a7e1c46c-471a-4cc4-9083-654274e94544` mantiene gli estremi a x10,00 mm,
y22,50 e y24,00 mm. Il millimetro centrale si sposta verso ovest a x9,95 mm
e passa da 0,20 a 0,30 mm. Due raccordi a 45° e le spalle sono larghi
0,20 mm.

Dopo refill e ricarica, KiCad conserva le 121 firme DRC per tipo, severità,
UUID e coordinate, i 574 gruppi elettrici e le 289 aperture su 189 reti.
Il replay verifica 917 coppie del checkpoint, quattro coppie del selettore
USB e la continuità dei cinque segmenti verso il gruppo preesistente di
21 pad. Conserva i gruppi delle quattro vie GND più vicine e verifica
2.121/2.121 punti sotto la sezione allargata su ciascuno dei piani
In1.Cu e In4.Cu. Il confronto del PCB serializzato conferma l'identità
di tutti gli oggetti fuori dai cinque segmenti, comprese le zone riempite.

La resistenza DC locale stimata, con rame esterno da 35 µm a 20 °C,
scende da 3,694 a 2,975 mΩ (−19,5%), raccordi inclusi. Restano aperte
le prove elettriche e termiche su scheda fisica. Zero chiusure candidate
e adottate.

Per riprodurre da un checkout completo, aggiungere la directory `MacOS`
di KiCad 10.0.7 al PATH ed eseguire `replay.py` con il Python incluso
in KiCad, passando una directory di destinazione ancora inesistente.
Il replay riusa pcbnew, kicad-cli e il controllo USB del progetto,
adattando il replay di `bfad6c34`. Due esecuzioni hanno prodotto lo
stesso `evidence.json` e lo stesso `refill-candidate/phy-joint.kicad_pcb`
byte per byte.
