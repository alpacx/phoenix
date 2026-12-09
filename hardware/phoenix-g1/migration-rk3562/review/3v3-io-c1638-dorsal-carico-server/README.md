# +3V3_IO C1638 · esito sospeso

Il DRC ufficiale di partenza conta 287 aperture su 189 reti. Il padre CAD è
`4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`,
sul commit base di prenotazione `94608b97ddfe`. Alle 17:00:45 UTC del 9 dicembre
2026 il riferimento locale `origin/hardware`, il registro operativo pubblicato
in `f5bf06066c0f` e i lock di lotto e zona concordavano per `phoenix-server`.
La delega di codex-root copre il solo lancio U1.1M4. Il lock generale U1 e
quelli PHY, DDR e Mac continuano ad applicarsi. La verifica del registro
locale non ha mostrato altri scrittori per gli oggetti delegati.

| Oggetto | Ruolo nel perimetro x35,70–41,40 y21,80–25,70 mm |
| --- | --- |
| C1638.1 (40,02; 23,00) | Nodo di disaccoppiamento B.Cu, pad mobile con il footprint |
| U1.1M4 (40,40; 22,60) | Carico, solo lancio F.Cu. Conservare U1.1M4–U1.1K3 |
| `44d2dbac-eba3-49aa-94e0-daf6c0550954` (36,025; 25,35) | Ingresso dalla dorsale In2.Cu da 0,25 mm, innesto locale |
| C1638.2, `33d0e07b-c972-4dbf-be25-db3cc12dccab` | Pad di ritorno e unico raccordo mobile B.Cu da 0,30 mm |
| `381a86f3-3710-4bf3-ac48-da008eef5955` (40,70; 23,60) | Via GND fissa di ritorno al gruppo U4.69 |

## Geometria

Sei pose in memoria, comprese quella iniziale, tre traslazioni e due rotazioni.
Le prove usano forme KiCad, piste B.Cu da 0,25 mm, In2.Cu da 0,25 mm e collo F.Cu
da 0,127 mm, con via ordinaria fuori pad da 0,45/0,20 mm. La via viene verificata
in proiezione sui sei strati contro rame estraneo, fori, pad e keepout. La griglia
più fine, da 12,5 µm, ha trovato 2.068 nodi raggiungibili dal carico e 3.660
dall'innesto per ciascuna posa, con zero siti di transizione per entrambi.
Le griglie 50 e 25 µm danno lo stesso esito. Dal retro il ritorno nominale
è già continuo sul padre. Nella prova di riposa a (40,15; 23,60) la pista
di ritorno geometrica è lunga 0,111 mm. La misura riguarda la sola traccia
in pianta e il ramo positivo rimane aperto.

La prova ottimistica toglie dal modello il rame di C1638 e il suo raccordo
dedicato, ed estende la ricerca del lancio F.Cu alla finestra prenotata.
A 12,5 µm estende inoltre il sondaggio dell'innesto a 1,50 mm dal punto
quotato, sempre entro la finestra. Raggiunge 3.622 nodi lato carico e 15.791
lato sorgente con zero siti di via. Questa estensione serve a diagnosticare
gli ostacoli e non costituisce una posa di progetto. I numeri valgono per
le griglie, la via e i vincoli verificati. Non c'è ancora una sede su cui
misurare percorso sorgente–carico, sezione utile sotto corrente o induttanza
dell'anello. Le larghezze di pista sono parametri geometrici di screening
senza qualifica elettrica o meccanica.

- **Lato carico.** A (40,4625; 22,5375) l'anello invade il land di 1M4 e
  incontra il ramo GND B.Cu `78e3d5a3-c392-4562-aca2-5590bcd3f969`.
  La distanza dall'asse del ramo è 0,3675 mm. Sottraendo metà larghezza del
  ramo restano 0,1175 mm fino al rame, rispetto ai 0,425 mm richiesti dal
  raggio della via e dalla clearance B.Cu. Spostare C1638 lascia questi due
  oggetti in posizione.
- **Lato dorsale.** A (35,95; 25,125) ostacolano la via i due segmenti
  ETH_TXD3 F.Cu `99a83ef0-a2ea-4810-8e83-ac1711812a1a` e
  `99d6d000-c86e-4108-9dfa-56c1fb1c01b9` e il ramo VDD_NPU_COM B.Cu
  `cd5cef9a-2dac-4e06-9a87-848c4fc27805`. Anche qui la riposa del passivo
  lascia intatta la strozzatura.
- **Ipotesi per una nuova prenotazione.** Cercare prima una sede fuori land
  con accesso da 1M4 e ritorno GND locale. Valutare una riposa del solo ramo
  GND da 0,50 mm nella sezione di attraversamento, con estremi e continuità
  fissi, solo dopo aver dimostrato che esiste una sede fuori land e aver
  concordato la modifica col titolare. Per la sorgente, cercare un innesto
  alternativo sulla dorsale oltre la finestra attuale prima di proporre
  spostamenti di ETH_TXD3. L'esito corrente non dimostra che questi interventi
  bastino.

## Controlli e consegna

Il DRC appena rigenerato conserva tutte le 121 firme di violazione per tipo,
oggetti e coordinate, sia sul padre sia sulla copia di controllo USB dopo
refill e reload. Il confronto delle aperture mantiene 287 su 189 reti e lo
stesso conteggio per rete. Nel DRC fresco del padre KiCad sceglie oggetti
terminali diversi per 44 ratline rispetto al report pubblicato. Le due
aperture C1638 e i gruppi verificati sono rimasti aperti o collegati come
sul padre. Passano 917 coppie pregresse, quattro C1612/R1503, quattro del
selettore USB e i due controlli locali U1.1M4–U1.1K3 e C1638.2–U4.69.
Il refill riguarda la copia di controllo USB. Lo screening non ha prodotto
un delta di lotto da ricaricare.

| Metrica | Esito |
| --- | --- |
| Calcolo delle tre ricerche | 30,561 s |
| Aperture iniziali e finali del padre | 287 → 287 |
| Chiusure su copia, ammissibili, adottate | 0 / 0 / 0 |
| Miglioramenti senza chiusure proposti | 0 |
| Hash e ora prima disponibilità candidato | Nessun candidato |
| Ora adozione | Nessuna adozione |

Il filtro read-only sul DRC ufficiale ha individuato questi gruppi per
accessi e ritorni. In disponibilità immediata il corridoio +3V3_IO è il
primo grazie alla delega, con due estremi verificati e zero accessi praticabili
sulle griglie provate. Sul PHY, distinto dal Mac GPU, le 24 ratline che
toccano U5 comprendono 11 MDI fra PHY, protezioni e J2, dieci RGMII al
fanout e agli strap e tre di gestione o bias (MDC, MDIO, RSET). Il gruppo
MDI condivide gli accessi delle coppie e il riferimento verso J2, il gruppo
RGMII condivide l'escape e i riferimenti del bus, mentre MDC/MDIO dipendono
dagli accessi riservati e RSET dal ritorno locale. Tutti e tre hanno zero
chiusure autorizzate in questa prenotazione. Il sud C1607 ha tre ratline
sul padre e resta sospeso dopo 7813ee0. Il gruppo W5/W8/Y8 appartiene al Mac.
Il report di sospensione resta locale per il revisore.

## Riproduzione

Usare KiCad 10.0.7 con Python pcbnew. Estrarre con `git archive f5bf06066c0f`
in una directory privata i percorsi `runs/c1612-r1503` e
`layout-c1612-r1503.json` sotto `experiments/phy-power-parallel`. Per il DRC
mantenere la gerarchia di progetto e le librerie del padre. Mettere sul
`PYTHONPATH` `hardware/phoenix-g1/tools`. Eseguire `screen.py PCB 50000`,
`screen.py PCB 25000` e `screen.py PCB 12500 --survey-tap`. L'unità della
griglia è nm e il tempo dipende dall'host. Lo script emette JSON e non salva il PCB.

Per i controlli del padre, estrarre anche `experiments/usb-current-selector`
e il PCB indicato da `layout-pmic-image-c468.json`. Eseguire il DRC del
padre con `kicad-cli pcb drc --format json -o baseline-fresh.json PCB` nella
radice privata. Usare il verificatore esistente `verify_layout_delta.py`,
con il manifest C1612/R1503 e `--write-temporary-board usb/phy-joint.kicad_pcb`,
poi ricaricare con `--check-temporary-board`. Nella cartella USB copiare le
regole del selettore e la tabella librerie del padre risolvendo `${KIPRJMOD}`
alla sua cartella originale. Eseguire il DRC USB in `usb/drc.json`. Lanciare
`check_parent.py RADICE_PRIVATA` con i percorsi originali sotto la radice
privata. Gli hash della copia USB dipendono dal replay KiCad e non sono hash
di candidati del lotto.
