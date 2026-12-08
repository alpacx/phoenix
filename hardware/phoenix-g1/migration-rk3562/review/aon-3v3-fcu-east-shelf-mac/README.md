# AON-3V3-FCU-EAST-SHELF-MAC

Sul checkpoint LCSC `8718a38e`, il tratto +3V3_AON su F.Cu
`29b5b174-60fb-4799-8d7c-fd6c1e821cf5` conserva gli estremi. La sezione
centrale di 0,850 mm passa da 0,25 a 0,35 mm e si sposta da y20,00 a
y19,95 mm. Due raccordi a 45° e le spalle sono larghi 0,25 mm.

Il confronto byte per byte dopo refill e ricarica conferma che il
resto del PCB è identico, comprese le zone In1.Cu e In4.Cu. KiCad
conserva le 121 firme DRC per categoria, severità, UUID e coordinate,
i 574 gruppi elettrici e le 289 aperture su 189 reti. Il replay verifica
anche le 917 coppie del checkpoint, le quattro coppie del selettore
USB e la continuità del ramo attraverso i cinque segmenti. I gruppi
delle quattro vie GND più vicine sono invariati. Entrambi i piani GND
coprono tutti i 2.121 punti campionati sul tratto allargato.

Con rame esterno da 35 µm a 20 °C, la resistenza DC stimata per il
tratto passa da 2,660 a 2,263 mΩ (−14,9%), inclusi i raccordi.
La stima riguarda la geometria locale. La qualifica elettrica su
scheda fisica resta aperta. Zero chiusure candidate e adottate.

Per riprodurre in un checkout completo del feature, aggiungere la
directory `MacOS` di KiCad 10.0.7 al PATH ed eseguire
`replay.py /tmp/phoenix-aon-east-shelf-replay` con il Python incluso
in KiCad. Usare una directory di destinazione ancora inesistente.
Il replay deriva da `99be4914` e riusa pcbnew, kicad-cli e le verifiche
di connettività del progetto, incluso il selettore USB. Due esecuzioni
indipendenti hanno generato lo stesso `evidence.json` e lo stesso PCB
in `refill-candidate/phy-joint.kicad_pcb`. Il JSON riporta l'hash SHA-256,
le coordinate e i conteggi.
