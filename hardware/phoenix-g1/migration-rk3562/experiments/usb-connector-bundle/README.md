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
| Ritorni locali | 25 pad GND nello stesso gruppo dei quattro pin GND di J1. Tutti hanno piste o vie collegate. Le zone riempite GND in In1 e In4 hanno un contorno ciascuna. |

La tabella pad/rete nel [rapporto](batch13-screen.json) distingue le coppie TX/RX di entrambe le orientazioni e i due terminali dei condensatori serie TX. Per SuperSpeed sono state provate le singole polarità come filtro di accesso, su PCB a piazzamento fisso. La ricerca usa una griglia di 0,05 mm, margine di 3 mm rispetto al rettangolo dei terminali, distanza del rame estraneo di 0,20 mm e guardia di 0,70 mm per le vie. In1 e In4 sono riservati alla massa. Il caso 7628 prova la larghezza di 0,30 mm e il caso 3313 0,10 mm per il fronte e 0,20 mm per la ricerca multistrato. Sul 3313, 0,10 mm è una misura dello studio e richiederebbe una regola locale autorizzata per essere adottata. La prova multistrato 3313 è un filtro di accesso. Lo studio dello stack propone 0,34 mm per la sezione controllata interna e 0,25 mm di gap. La ricerca non applica vincoli di accoppiamento, skew o qualità del piano e il suo esito vale per le finestre e geometrie indicate. [Report sugli stack e vincoli elettrici](../../review/stack-high-speed.md)

Per USB2, il controllo geometrico indipendente su J1.B6 raggiunge 24 nodi di griglia e si ferma a 0,5025 mm dal centro del pad. Individua J1.B5, J1.B7, la keepout, la via di USB_CC2 e un tratto USB_DM. Togliendo la sola via USB_CC2 su una copia diagnostica si raggiungono 29 nodi, senza accesso ad A6 o a un sito di via. Questo distingue il batch13 dalla [prova storica](../phy-power-parallel/usb-dp-b6-physical-barriers.json), nella quale la stessa rimozione sbloccava A6. Il bypass della sola gamba DM è già stato [respinto](../phy-power-parallel/rejected-306-crystal-decap-single-leg.json) in un checkpoint precedente. Per SuperSpeed, anche gli studi storici sulla [posa di U8](../phy-power-parallel/usb-u8-j1-four-port-esd-placement.json) e sulle [vie appaiate di J1.B2/B3](../phy-power-parallel/usb-j1-b2-b3-paired-offpad-fanout.json) documentano gli ostacoli locali. I risultati storici hanno hash distinti.

L'inventario VBUS include tutte le piste sui due rail, per strato e larghezza, e le dimensioni delle vie. Le sezioni In2 larghe 1,50 mm sommano 36,683 mm sul RAW e 37,674 mm sul PROTECTED. A 20 °C con rame nominale da 15,2 µm, la somma delle resistenze dei singoli segmenti di quella sezione è circa 27,74 e 28,49 mΩ. Le somme includono eventuali diramazioni. Per prevedere caduta e dissipazione tra i connettori servono topologia dei rami, ripartizione della corrente sulle vie e resistenza dei contatti e dei due interruttori. I ritorni indicano continuità geometrica. L'impedenza del percorso di scarica ESD, l'inrush, la caduta sotto carico, la temperatura e la validazione fisica restano aperti. Anche impedenza, simmetria, riferimenti lungo le piste e skew dei canali USB richiedono un candidato completo e uno stack definito.

## Riproduzione

Dalla root del repository, con Python KiCad 10 e NumPy. La variabile `KICAD_CLI` può indicare il percorso della CLI.

```sh
KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"$KICAD_PYTHON" hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle/screen.py
```

## Riassetto e variante VBUS sul checkpoint PWR

Il [checkpoint PWR](../phy-power-parallel/layout-batch13-pwr-local.json) ha 294 unioni aperte. Su copie, il [riassetto congiunto](pwr-joint-contacts.json) libera i sei tratti della giunzione USB_DM esistente e sei elementi a partire dal lancio J1.B5 di CC2. Prova tutti i sei ordini di ripristino D+, D− e CC2, con tre combinazioni di strati e guardia delle vie. Nessuna delle 18 prove completa le tre giunzioni. D+ o D− posata per prima trova un tratto frontale da 1,107 mm nella zona in cui le due polarità si incrociano. Due prove completano CC2 e D−, ma il percorso residuo per D+ resta chiuso. La ricerca usa piste da 0,20 mm e una finestra locale con margine di 1,65 mm. Le geometrie parziali restano diagnostiche.

SuperSpeed conserva la posa di mux e protezioni. Il [controllo delle vie](pwr-ss-via-pairs.json) trova tre e sette siti singoli per U6.17 e U6.16. La distanza massima fra i due insiemi è 0,140 mm contro un minimo di screening di 0,652 mm. U6.21 e U6.20 non trovano siti. Spostando sul fronte i condensatori di accoppiamento, [6 e 1 pose per coppia](pwr-ss-front-capacitors.json) superano il controllo dei cortili ma incontrano rame estraneo. Liberando anche U19 e il suo rame collegato in una [copia diagnostica](pwr-ss-front-capacitors-u19-released.json), 531 e 56 pose superano i cortili, e zero superano il rame. Le prove sono limitate alle geometrie di lancio e alle finestre dei rapporti.

Il [coupon VBUS_RAW](../phy-power-parallel/layout-batch13-usb-vbus-width.json) allarga da 0,50 a 0,70 mm un segmento frontale di 2,159 mm. Questo segmento collega il nodo C1901.1 ai cinque pad di ingresso di U24. Il taglio su una copia interrompe il collegamento di tutti e cinque da J1 e lascia i cinque pad nello stesso gruppo. Per il solo segmento, a 20 °C con rame nominale da 35 µm, la resistenza stimata scende da 2,127 a 1,519 mΩ e la caduta stimata scende di 1,823 mV a 3 A. Il confronto poligonale mostra In1 e In4 identici al PWR. Sotto la proiezione del nuovo tratto, In1 copre 1,8000 mm² su 1,8967 mm², con un vuoto residuo di 0,0967 mm². Il DRC mantiene 121 firme preesistenti e 294 unioni aperte. Il PCB ricaricato supera la prova con 912 coppie di layout e 4 del selettore. Corrente ammissibile, temperatura, caduta complessiva, transitori ed ESD restano da qualificare. [Verifica](../phy-power-parallel/runs/batch13-usb-vbus-width/verification.json) · [DRC](../phy-power-parallel/runs/batch13-usb-vbus-width/drc.json) · [Selettore](../phy-power-parallel/runs/batch13-usb-vbus-width/usb.json)

Dalla root, usando `KICAD_PYTHON` definito sopra

```sh
EXPERIMENTS=hardware/phoenix-g1/migration-rk3562/experiments
USB="$EXPERIMENTS/usb-connector-bundle"
PWR="$EXPERIMENTS/phy-power-parallel/layout-batch13-pwr-local.json"
TOOLS=hardware/phoenix-g1/tools
"$KICAD_PYTHON" "$USB/screen_joint_contacts.py"
"$KICAD_PYTHON" "$TOOLS/find_usb3_mux_barrel_pairs.py" --checkpoint "$PWR" --output "$USB/pwr-ss-via-pairs.json"
"$KICAD_PYTHON" "$TOOLS/fit_usb3_tx_coupling_pair.py" --checkpoint "$PWR" --output "$USB/pwr-ss-front-capacitors.json"
"$KICAD_PYTHON" "$TOOLS/fit_usb3_tx_coupling_pair.py" --release-u19 --checkpoint "$PWR" --output "$USB/pwr-ss-front-capacitors-u19-released.json"
"$KICAD_PYTHON" "$USB/widen_vbus.py"
```

## Ripresa sul checkpoint Ethernet RXD2

Il [coupon aggiornato](../phy-power-parallel/runs/eth-rxd2-usb-vbus-width/README.md)
riapplica lo stesso allargamento VBUS sul checkpoint Ethernet RXD2. Mantiene
292 unioni aperte, 121 firme DRC e gli stessi poligoni di massa. Il selettore
sulla copia ricaricata verifica 914 coppie di layout e quattro proprie.

Una seconda ricerca USB2 ha provato una geometria diversa dalle precedenti
prove sequenziali. Ha cercato due vie passanti da 0,45/0,20 mm per una sola
polarità, con lancio frontale fino a 2,0 mm, griglia di 25 µm e separazione
fra centri delle vie di almeno 0,65 mm. Con la guardia delle vie da 0,70 mm
non trova coppie, anche liberando i 12 elementi del lancio CC2 e del ponte
DM. A 0,45 mm, liberando solo i sei elementi di CC2 e mantenendo DM,
D+ dispone di un solo sito B6 a (7,05 mm, 20,55 mm) e 30 siti A6
abbinabili. Le 60 combinazioni di strato e sito raggiungibili nel modello
restano su In2 o B.Cu. Il solo barile B6, senza aggiungere piste D+ o
il barile A6, blocca il ripristino di CC2 nelle finestre provate.
Nessun raccordo USB2 è stato adottato. [Ricerca](eth-rxd2-connector-via-pairs.json)

Dalla root, con `KICAD_PYTHON` definito sopra

```sh
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/widen_vbus.py" --parent layout-eth-rxd2-strap.json --name eth-rxd2-usb-vbus-width
"$KICAD_PYTHON" "$USB/screen_connector_via_pairs.py"
```

## Riassetto USB sul checkpoint eMMC

Il [riassetto di U9 e CC2](emmc-usb-placement.json) parte dal
[checkpoint eMMC](../phy-power-parallel/layout-peripheral-rxd0-emmc-vccq.json)
e mantiene il ponte D−. Su copie temporanee libera i raccordi locali
CC1, CC2 e massa di U9 e il lancio CC2 di J1. Nella finestra x = 9,50–13,75 mm,
y = 14,25–19,25 mm, con griglia di posa da 0,25 mm, quattro orientazioni
e controllo rame e cortili su entrambi i lati, trova 16 pose posteriori
e zero frontali. Prova tre ordini di ripristino per ciascuna posa, per un
totale di 48. Dieci pose consentono il primo tratto da J1.B5 a U9.5,
ma nessuna consente a seguire D+. Nei 16 tentativi che ripristinano prima
i due ritorni U9, nessuno raggiunge il raccordo CC1 al ramo di J1.
Le geometrie parziali restano diagnostiche.

La prova indipendente occupa il sito (7,05 mm, 20,55 mm) con una via D+.
La via CC2 originale e il suo lancio vengono rimossi prima del salvataggio
e il file ricaricato dal router contiene il net USB_DP per la via
provvisoria. Il ripristino di CC2 resta chiuso in tutte le otto
combinazioni di rilascio del rame locale CC1, VBUS_RAW e +3V3_AON.
Il risultato vale per il sito D+ e la finestra provati.
La stessa verifica di serializzazione è stata applicata anche alla
[prova RXD2](eth-rxd2-connector-via-pairs.json), che conferma l'esito negativo.

Il [coupon indipendente VBUS](../phy-power-parallel/runs/peripheral-emmc-usb-vbus-chain/README.md)
allarga due tratti critici a monte e a valle di U24. Mantiene
290 unioni aperte, 121 firme DRC, gli stessi poligoni di massa e
916 coppie di layout più quattro del selettore.

Dalla root, con `KICAD_PYTHON` definito sopra

```sh
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/screen_emmc_usb_placement.py"
"$KICAD_PYTHON" "$USB/widen_vbus_chain.py"
```

## Traslazione lungo bordo sul checkpoint Ethernet CFG_EXT

Sul [checkpoint Ethernet CFG_EXT](../phy-power-parallel/layout-eth-cfg-ext.json)
abbiamo traslato insieme J1, U7, U8 e U9 lungo Y, con otto offset da ±0,25
a ±1,00 mm. La quota X e la proiezione nominale oltre il bordo restano
quelle del [disegno meccanico](../../review/mechanical-batch13-pwr-local.md).
Il progetto non definisce una tolleranza del vano USB-C in Y. Le prove sono
reversibili e qualsiasi adozione richiederebbe la verifica di apertura,
inserzione, corsa del plug e ingombro del cavo.

La ricerca trasla anche le piste e vie locali dei net CC1, CC2, D−,
VBUS_RAW e massa interamente entro x < 9,20 mm e y = 14,25–25,75 mm.
Cinque delle otto pose evitano sovrapposizioni di courtyard. Tutte
presentano interferenze dei pad con piste estranee, da 11 a 39.
La ricerca a griglia da 25 µm non trova alcun D+ fra B6 e A6, sia
con il rame traslato sia liberando il lancio CC2. Le copie di prova non
richiudono i raccordi ai punti fissi del PCB. Nessuna posa è adottata.
[Risultati](eth-cfg-ext-usb-translation.json)

Dalla root, con `KICAD_PYTHON` definito sopra

```sh
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/screen_connector_translation.py"
```

Il [coupon indipendente VBUS a larghezza graduata](../phy-power-parallel/runs/eth-cfg-ext-usb-vbus-shoulder/README.md)
documenta anche il ramo verso U15 e verifica 917 coppie di layout più
quattro del selettore senza variazioni di DRC, piani di massa o unioni.

## Fanout USB2 lato protezione sul checkpoint Ethernet CFG_EXT

Con J1 fermo e il ponte D− esistente, la ricerca prova la coppia
J1.A6–U9.1 e J1.A7–U9.2 dopo il riposizionamento di U9.
La finestra della posa è x = 7,25–15,75 mm e y = 11,50–23,00 mm,
a passi di 0,50 mm e su entrambi i lati. Per ciascuna configurazione
del lancio CC2, il controllo dei pad e dei courtyard seleziona
260 pose geometriche. Si campionano 24 pose distribuite nella finestra
e due ordini di posa per coppia.

Con il lancio CC2 mantenuto, nessuna delle 48 prove traccia entrambe
le polarità. Liberando il lancio, 12 prove tracciano entrambe
le polarità con 2–4 vie per tratta e almeno 1,602 mm di differenza
fra le lunghezze geometriche. Tre si fermano al ripristino di U9.5.
Nelle altre nove il ripristino si ferma fra J1.B5 e il rame CC2
mantenuto. Le copie parziali lasciano quindi aperte le prove di DRC,
continuità e riferimento per il fanout completo.
[Ricerca della coppia prima del ripristino](eth-cfg-ext-usb2-esd-fanout.json)

Una seconda prova ripristina CC2 prima della coppia sulle 12 pose
che avevano tracciato D+ e D−. Dei 24 ordini, 22 raggiungono il raccordo
di U9.5 ma si fermano al lancio J1.B5. Nessun fanout viene adottato.
[Ripristino CC2 prima della coppia](eth-cfg-ext-usb2-esd-cc2-first.json)

Il filtro indipendente delle due vie di lancio presso U9.1/2 nella posa
attuale, con griglia da 25 µm, larghezza e clearance da 0,20 mm e
limite di 2,0 mm per i lanci, trova 155 e 100 siti singoli alla guardia
di 0,45 mm. Fra questi ci sono 3.462 combinazioni con distanza fra
centri di almeno 0,65 mm. Alla guardia di 0,70 mm il filtro non trova siti.
La combinazione geometrica dei centri non verifica la convivenza dei due
lanci, il rame del resto del percorso, i ritorni o l'impedenza.

Il DRC nativo del PCB padre conserva le 121 firme e 289 unioni aperte.
La copia ricaricata con il selettore verifica 917 coppie di layout
e quattro del selettore. L'hash del checkpoint padre coincide.


Dalla root, con `KICAD_PYTHON` definito sopra

```sh
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/screen_usb2_esd_fanout.py"
"$KICAD_PYTHON" "$USB/screen_usb2_esd_fanout.py" --cc2-first
```

## VBUS detect e verifiche USB2 lato periferico

Sul [checkpoint Ethernet CFG_EXT](../phy-power-parallel/layout-eth-cfg-ext.json),
il gruppo SOC_VBUS_DET è già continuo fra C1503.1, R1505.2 e R1506.1.
Sono presenti due tratti da 0,20 mm su F.Cu, per 2,120 mm complessivi.
R1505.1 raggiunge il gruppo +3V3_IO e C1503.2/R1506.2 il gruppo GND di J1.
Il DRC indica una sola unione aperta per SOC_VBUS_DET, verso U1.1P14.
Nello schema il partitore è alimentato da +3V3_IO. Con un gradino
ideale a 3,3 V, 100 kΩ, 1 MΩ e 100 nF producono circa 3,0 V a regime
e una costante di tempo di 9,09 ms. Rampa del rail, perdite, soglie
del pin e funzionamento richiedono verifica sul sistema.

La catena di rilevamento VBUS del mux ha già continuità fra R601.2 e
R605.1, R605.2 e R606.1, R606.2 e U6.5. Il gruppo VBUS_PROTECTED collega
R601.1 e U6.30 a C1902.1. D+/D− del connettore hanno terminali su J1, U9 e
U1. Le coppie ADDON_USB terminano su J3 e U1. Nessuna delle quattro reti
D+/D− usa U5 o U6. Le unioni del ramo VBUS detect e delle coppie ADDON_USB
richiedono lavoro su U1. Il fanout locale J1–U9 è trattato dalle prove
precedenti. [Inventario riproducibile](eth-cfg-ext-peripheral-usb-sense.json)

Il PCB è conservato con 289 unioni aperte, 121 firme DRC e un contorno
GND su ciascuno dei due piani. Il selettore verifica 917 coppie di layout
e quattro proprie.

Dalla root, con `KICAD_PYTHON` definito sopra

```sh
USB=hardware/phoenix-g1/migration-rk3562/experiments/usb-connector-bundle
"$KICAD_PYTHON" "$USB/audit_peripheral_usb_sense.py"
```
