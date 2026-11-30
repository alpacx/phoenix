# Bundle USB del batch13

Lo screening usa il PCB del [checkpoint batch13](../phy-power-parallel/layout-batch13.json). Il perimetro comprende i contatti di J1, le protezioni U7/U8/U9, il mux U6 con C601–C604 sul lato connettore e il percorso di ingresso VBUS fino all'uscita locale U15. I pad del SoC U1, il PHY Ethernet e gli altri blocchi restano fuori dal perimetro. Nessuna posa, regola o pista è stata cambiata. La prova con il selettore usa una copia temporanea.

| Verifica | Risultato |
| --- | --- |
| DRC nativo, stessa identità delle segnalazioni archiviate | 121 `via_dangling`, 295 unioni aperte |
| Copia ricaricata con selettore USB | 911 coppie di layout e 4 del selettore, zero nuove violazioni |
| USB2 a 0,20 mm | 0 percorsi in 6 prove, per J1.B6–A6 e J1.A6/A7–U9.1/2 su F.Cu e con accesso F.Cu/In2/In3/B.Cu |
| SuperSpeed, inviluppo 7628 | 0 percorsi in 32 prove, 9 con estremità bloccata e 23 senza percorso |
| SuperSpeed, accesso 3313 | 0 percorsi in 32 prove |
| VBUS | 13 pad VBUS_RAW e 15 VBUS_PROTECTED in due gruppi continui, connessione U15.5–C1203.1 confermata |
| Ritorni locali | 24 pad GND nello stesso gruppo dei quattro pin GND di J1. Tutti hanno piste o vie collegate. Le zone riempite GND in In1 e In4 hanno un contorno ciascuna. |

La tabella pad/rete nel [rapporto](batch13-screen.json) distingue le coppie TX/RX di entrambe le orientazioni e i due terminali dei condensatori serie TX. Per SuperSpeed sono state provate le singole polarità come filtro di accesso, su PCB a piazzamento fisso. La ricerca usa una griglia di 0,05 mm, margine di 3 mm rispetto al rettangolo dei terminali, distanza del rame estraneo di 0,20 mm e guardia di 0,70 mm per le vie. In1 e In4 sono riservati alla massa. Il caso 7628 prova la larghezza di 0,30 mm e il caso 3313 0,10 mm per il fronte e 0,20 mm per la ricerca multistrato. Sul 3313, 0,10 mm è una misura dello studio e richiederebbe una regola locale autorizzata per essere adottata. La prova multistrato 3313 è un filtro di accesso. Lo studio dello stack propone 0,34 mm per la sezione controllata interna e 0,25 mm di gap. La ricerca non applica vincoli di accoppiamento, skew o qualità del piano e il suo esito vale per le finestre e geometrie indicate. [Report sugli stack e vincoli elettrici](../../review/stack-high-speed.md)

Per USB2, il controllo geometrico indipendente su J1.B6 raggiunge 24 nodi di griglia e si ferma a 0,5025 mm dal centro del pad. Individua J1.B5, J1.B7, la keepout, la via di USB_CC2 e un tratto USB_DM. Togliendo la sola via USB_CC2 su una copia diagnostica si raggiungono 29 nodi, senza accesso ad A6 o a un sito di via. Questo distingue il batch13 dalla [prova storica](../phy-power-parallel/usb-dp-b6-physical-barriers.json), nella quale la stessa rimozione sbloccava A6. Il bypass della sola gamba DM è già stato [respinto](../phy-power-parallel/rejected-306-crystal-decap-single-leg.json) in un checkpoint precedente. Per SuperSpeed, anche gli studi storici sulla [posa di U8](../phy-power-parallel/usb-u8-j1-four-port-esd-placement.json) e sulle [vie appaiate di J1.B2/B3](../phy-power-parallel/usb-j1-b2-b3-paired-offpad-fanout.json) documentano gli ostacoli locali. I risultati storici hanno hash distinti.

L'inventario VBUS include tutte le piste sui due rail, per strato e larghezza, e le dimensioni delle vie. Le sezioni In2 larghe 1,50 mm sommano 36,683 mm sul RAW e 37,674 mm sul PROTECTED. A 20 °C con rame nominale da 15,2 µm, la somma delle resistenze dei singoli segmenti di quella sezione è circa 27,74 e 28,49 mΩ. Le somme includono eventuali diramazioni. Per prevedere caduta e dissipazione tra i connettori servono topologia dei rami, ripartizione della corrente sulle vie e resistenza dei contatti e dei due interruttori. I ritorni indicano continuità geometrica. L'impedenza del percorso di scarica ESD, l'inrush, la caduta sotto carico, la temperatura e la validazione fisica restano aperti. Anche impedenza, simmetria, riferimenti lungo le piste e skew dei canali USB richiedono un candidato completo e uno stack definito.

## Riproduzione

Dalla root del repository, con Python KiCad 10 e NumPy. La variabile `KICAD_CLI` può indicare il percorso della CLI.

```sh
KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$KICAD_PYTHON" hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle/screen.py
```
