# Quarzo Wi-Fi vicino a U25 e ritorni su entrambi i piani

Padre ufficiale `51da045b56d340102f29c9b6afae0bde1223e41e`. Manifest `layout-auto-144-47bf7b70.json` con SHA-256 `0d77aa42bc4d8b66569e83656672ac6976f82d4ecbb90c105d7cc6158ff696a5`. PCB `47bf7b7011a68758fa1202ae150ccc2e4ca7589065ec9841ec5db443e444a8f1`.

Candidato `84aee66ae4413fbbec0c6311e690a5c7d10ecb7fc45c45580e2a9404d5e666b1`. Per riprodurlo dalla radice con TMPDIR impostata eseguire `PHOENIX_REGISTRY="$HOME/.local/state/phoenix-queue/repo" bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-wifi-y2002-est.sh`. Il replay usa il commit sopra, un solo stadio e route.json in µm. Riempie, salva, riapre e confronta scheda e verifiche.

## Due chiusure

Y2002 passa dal fronte a (39 · 30) al retro a (72,215 · 29,438) con orientamento 0°. Anche R2004, C2008 e C2009 passano sul retro. Restano fermi U25 e J2. Le tre reti dell'oscillatore usano solo B.Cu da 200 µm senza via.

| Percorso | Lunghezza nel piano |
|---|---:|
| U25.10 – C2008.1 su WIFI_XIN | 3,57492 mm |
| C2008.1 – Y2002.1 su WIFI_XIN | 3,55290 mm |
| U25.11 – R2004.1 su WIFI_XOUT | 4,43776 mm |
| R2004.2 – Y2002.3 su WIFI_XTAL_OUT | 6,13923 mm |
| Y2002.3 – C2009.1 su WIFI_XTAL_OUT | 1,99778 mm |

C2002 ora affianca U25.9 sul retro. Il rame complessivo WIFI_VBAT scende da 28,65064 a 21,69128 mm. Conservati 1 mm su In3, 500 µm fra modulo e vie e 400 µm verso il condensatore. La via di R525 passa da (72,815 · 32,204) a (67,790 · 27,650), con derivazione corta su In2. Il rame +3V3_PHY scende da 95,21649 a 80,74602 mm. Il raccordo +3V3_IO resta da 250 µm. R516 trasla a est di 1,110 mm. Ripresi PHY_RESET_N, ETH_CENTER_TAP, i due segnali I2C0, WIFI_REG_ON e WIFI_HOST_WAKE. Su quest'ultima il tratto precedente terminava a (65,375 · 26,325) oltre il bordo della piazzola. La nuova pista raggiunge il centro di U25.13 e resta continua dopo erosione di 99 µm. Nelle cinque vie elencate in unflash si eliminano le corone sugli strati senza contatto, a diametri e fori invariati.

### Protezione e coppie Ethernet

U22 trasla di 31 µm verso nord per lasciare passare Y2002. Gli accessi a U22.1, .2, .4 e .5 terminano al centro dei pad. Conservate le vie MDI e le geometrie MDI2 e MDI3. Sotto i rami modificati delle coppie non rimane superficie scoperta fuori dagli antipad propri. Lunghezze del rame planare in mm, esclusi i barilotti.

| Coppia | P prima e dopo | N prima e dopo | P meno N prima e dopo |
|---|---|---|---|
| MDI0 | 7,209178 → 7,189425 | 6,956123 → 6,936370 | 0,253055 → 0,253055 |
| MDI1 | 11,171270 → 11,158637 | 10,828038 → 10,815406 | 0,343232 → 0,343231 |

Sono ancora aperti i rami verso U5. Restano da verificare ritardo elettrico, impedenza, diafonia, efficacia dei clamp e immunità ESD.

## Ritorni

Le nuove cuciture GND da 450/200 µm a (66,066 · 24,717), (72,257 · 29,000) e (72,985 · 32,950) portano le vie comuni da 317 a 320. Tutte sono connesse a U4.69. Nessuna delle 567 distanze al ritorno più vicino aumenta. Migliorano 12 distanze, fra cui I2C0_SCL da 1,6601 a 1,5586 mm, WIFI_REG_ON da 0,8559 a 0,7040 e +3V3_PHY da 1,1724 a 1,0127. Le masse del quarzo, dei carichi e di U22 hanno prove di continuità sul rame locale in [vincoli.json](vincoli.json).

Un poligono di massa per piano. Su ciascuno si perdono 2,50907 mm² lordi e si recuperano 3,71782 mm². Nove oggetti interessati su In1 e undici su In4. Nessuna perdita su MDI, LPDDR4, WIFI_ANT o USB. Esclusi gli antipad propri, copertura integrale sotto le piste modificate dell'oscillatore e sotto tutti i pad mossi. Restano al massimo 15.542,743 µm² per oggetto su WIFI_VBAT presso le due vie e 0,044 µm² su WIFI_REG_ON. Misure per UUID in [margini.json](margini.json).

## Ricaricamento e riserve

Da 144 a 142 aperture su 129 reti. Le 429 isole diventano 427 con le sole fusioni U25.10–Y2002.1 e U25.11–R2004.1. Invariati i 2.008 pad per UUID, riferimento, numero e rete. Otto tagli singoli indipendenti lasciano ogni volta la sola chiusura complementare. Quattro doppi tagli ripristinano l'intera partizione del padre. Verificate 1.066 coppie pregresse e due nuove, 1.052 controlli inclusi 41 mirati di cui 29 aggiunti, 2.120 verifiche complessive e quattro controlli USB separati. Identici impostazioni e DRC con il selettore USB. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e gravità. I marcatori di apertura cambiano di 47 in meno e 45 in più, saldo −1 sulle sole WIFI_XIN e WIFI_XOUT. Si vedano [verifica.json](verifica.json), [selector.json](selector.json) e [drc-delta.json](drc-delta.json).

Invariati progetto, regole, librerie, 106 UUID riservati, finestre U2 e AON. Le 35 verifiche per erosione comprendono le tre reti del quarzo, le coppie, le alimentazioni, i segnali deviati e i ritorni. Controllati con Gerber ed Excellon 156 tratti di pista, 17 vie e 24 piazzole. Il confronto comprende 281 variazioni del rame fra rimozioni, aggiunte e modifiche.

| Controllo | Margine residuo in µm |
|---|---:|
| Pista verso rame al passo di U22 | 0 |
| Pista verso foro | 5,61734 |
| Contatto verso rame al passo di U22 | 0 |
| Contatto verso foro | 38 |
| Corona verso rame | 0,499646 |
| Foro verso rame | 0,499113 |
| Foro verso piazzola | 18,624094 |
| Foro verso foro | 51,614495 |
| Corona oltre 100 µm | 25 |
| Courtyard fra U22 e Y2002 | 9 |
| Pista oltre il raggio conservativo di 2,711 mm di H8105 | 3,93453 |
| Piazzole oltre lo stesso raggio | 408,41805 |

I residui nulli e submicrometrici sono geometrici. Da qualificare in assemblaggio i quattro cambi lato, la serigrafia del pin 1 del quarzo importato, il gioco sotto J2 e presso H8105. Da misurare carichi parassiti, avviamento e stabilità del quarzo, integrità dei segnali, EMC, alimentazioni e termica. Restano aperte maschera, tolleranze CAM e producibilità.
