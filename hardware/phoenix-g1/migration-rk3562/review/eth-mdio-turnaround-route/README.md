# ETH-MDIO-TURNAROUND-ROUTE

**Sospeso.** Il modello elettrico consente di mantenere R514 da 1,5 kΩ
sull'attuale piazzamento a 2,5 MHz, date le ipotesi sotto, con una derivazione
da 7,09–8,28 mm. Le sei geometrie studiate non superano lo screening del
rame fisso. Restano aperti tutti e tre i raccordi. Il primo ostacolo comune
alle due topologie è l'uscita frontale dei pin MDC e MDIO sia del PHY sia del SoC.

## Base e riproduzione

Pad letti dal PCB e ricondotti agli UUID del DRC salvato.

| Pad | XY in mm | Rete |
|---|---|---|
| U1.AC1 | 36,500 / 24,500 | ETH_MDC |
| U5.13 | 65,400 / 32,000 | ETH_MDC |
| U1.AC2 | 37,000 / 24,500 | ETH_MDIO |
| U5.14 | 65,400 / 31,600 | ETH_MDIO |
| R514.1 | 62,507378 / 38,068002 | ETH_MDIO |

Aperture inventariate: U1.AC1–U5.13, U1.AC2–R514.1 e R514.1–U5.14.
L'alimentazione R514.2–C515.1 figura già nel manifest di verifica. In linea
significa che la pista MDIO passa per la piazzola R514.1, con il resistore
collegato verso +3V3_PHY in entrambe le topologie. La variante a derivazione
porta la pista principale da U1.AC2 a U5.14 e collega R514.1 a un tee.

Da root:

```sh
python3 hardware/phoenix-g1/migration-rk3562/review/eth-mdio-turnaround-route/study.py
```

Lo script controlla il padre della prenotazione `cd71b1c5566f`, il manifest
LCSC e i due PCB del checkpoint. Il SHA-256 del PCB LCSC è
`8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`.
[geometry.json](geometry.json) registra gli hash, le coordinate e i riferimenti.
La riga del registro e il lock del lotto confermano la prenotazione
phoenix-server in sola lettura. Le zone U1 e U5 hanno lock separati.
Il DRC salvato conta 289 aperture e 121 segnalazioni. L'analisi usa una copia
temporanea del PCB, mantenuta identica byte per byte. KiCad CLI non era
disponibile per rieseguire il DRC nativo.

## Geometrie sul checkpoint

Finestre x36–66 e y24–39 mm. Per ciascuna topologia, confronto su F.Cu, su
MDC In2.Cu / MDIO In3.Cu e con gli interni scambiati. Riferimenti studiati
In1.Cu per F.Cu e In2.Cu, In4.Cu per In3.Cu. Piste ipotetiche da 0,20 mm e
PTH da 0,45/0,20 mm. Clearance generale 0,20 mm, eccezioni sperimentali
U1/LPDDR4 a 0,0762 mm applicate nello screening. Distanza foro-foro 0,25 mm.
Il campionamento delle piste è al passo di 0,05 mm o migliore.

| Ipotesi | Segmenti MDC / MDIO con ostacoli | PTH MDC / MDIO con ostacoli | Campioni MDC / MDIO privi di riferimento |
|---|---:|---:|---:|
| In linea, F.Cu | 3 / 5 | 0 / 0 | 38 / 62 |
| In linea, In2 / In3 | 5 / 7 | 2 / 4 | 37 / 92 |
| In linea, In3 / In2 | 5 / 7 | 2 / 4 | 62 / 66 |
| Derivazione, F.Cu | 3 / 5 | 0 / 0 | 38 / 115 |
| Derivazione, In2 / In3 | 5 / 7 | 2 / 3 | 37 / 138 |
| Derivazione, In3 / In2 | 5 / 7 | 2 / 3 | 62 / 115 |

La ricerca locale esplora separatamente le cinque uscite con piste da
0,20 mm. La tabella riporta i punti raggiungibili alle due risoluzioni,
i campioni sul confine della finestra locale e i siti PTH ordinari validi
a 25 µm. Il controllo PTH richiede un anello interamente dentro la
prenotazione e fuori dal land sorgente.

| Pad | Finestra XY (mm) | Punti a 50 / 25 µm | Campioni al confine a 25 µm | Siti PTH a 25 µm |
|---|---|---:|---:|---:|
| U1.AC1 | x36–39, y24–27 | 37 / 134 | 0 | 0 |
| U1.AC2 | x36–39, y24–27 | 40 / 147 | 0 | 0 |
| U5.13 | x64–66, y30–33 | 12 / 23 | 0 | 0 |
| U5.14 | x64–66, y30–33 | 12 / 23 | 0 | 0 |
| R514.1 | x61–64, y36–39 | 1839 / 7418 | 178 | 0 |

R514.1 raggiunge il margine della propria finestra su F.Cu, mentre le
quattro uscite U1 e U5 restano confinate nelle rispettive finestre. Gli
UUID degli ostacoli sul contorno delle aree raggiungibili sono nel JSON. Il controllo approssima i land
non circolari con rettangoli, usa punti campionati e tiene fissi i riempimenti.
Questa prova circoscrive l'ostacolo nella finestra osservata. Servono un DRC
nativo e una verifica di riferimento con gli antipad effettivi per un futuro
itinerario fisico. I campioni dei piani sono al centro della pista e
descrivono il rame già riempito, senza stimare la continuità del ritorno
dopo l'aggiunta delle vie. La ricerca locale è un sondaggio su griglia.

## Margini elettrici e soglie

[timing.csv](timing.csv) contiene 72 casi. Il RTL8211F-CG rev. 1.9
specifica 10 ns di setup e hold PHY, periodo MDC minimo di 80 ns con
impulsi alti e bassi di almeno 32 ns, t6 PHY di 0–60 ns e turnaround
Clause 22 Z0. Sono stati provati 80, 320 e 400 ns, duty cycle 50%, soglia
alta di studio 0,7·VDD e soglia bassa di 0,8 V a 3,3 V. I 300 ns di t6
sono una sensibilità separata. Fonti: [Realtek rev. 1.9, §§7.5, 10.5–10.6.1](https://www.scribd.com/document/766949405/RTL8211F-D-I-CG-DataSheet-1-9) e [Rockchip RK3562 rev. 2.1](https://rockchip.fr/RK3562%20datasheet%20V2.1.pdf).

Per il controller si assume lancio sul fronte discendente e campionamento
sul successivo fronte ascendente per la scrittura. In lettura il PHY
lancia sul fronte ascendente ricevuto, il MAC campiona sul fronte ascendente
successivo e riserva 10 ns di setup e 0 ns di hold. Durante il primo bit di
TA il modello rilascia il MAC a 0 oppure 20 ns dalla discesa precedente,
partendo da MDIO basso. Il pull-up carica la rete in alta impedenza.
La riga relativa a TA alto misura il recupero a 10 ns dal campionamento
ipotizzato. È una soglia di studio sul tratto Z. Il basso del bit seguente
è comandato dal PHY e ricade nel budget di assestamento del dato letto se
rispetta la stessa finestra di lancio. Il margine di hold in lettura è
zero nel budget prudenziale: il t6 minimo è zero e il budget non accredita
il volo nominale dell'andata e ritorno. Il CSV riporta anche quest'ultimo
separatamente.

La stima concentrata include 5 pF per pin, 2 pF fissi, 0,10 pF/mm di
pista, 0,4 pF per PTH, 75 Ω equivalenti per il driver e 1,515 kΩ per R514
(+1%). Le velocità di propagazione corrispondono a 6,0 ps/mm sul fronte e
7,1 ps/mm all'interno, dalla sensibilità allo stackup di progetto.
La mutua MDC–MDIO è variata a 0,15 e 0,60 pF come scenario indipendente
dallo strato. Il salto avverso viene dalla divisione capacitiva
`VDD × Cm / (Cbase + Cm)`; usare Cbase priva della capacità della
derivazione evita di attribuire al ramo un beneficio immediato. Si
sottrae il salto dal margine di tensione prima di calcolare il tempo
RC. Il calcolo include lo skew di volo MDC–MDIO e lascia spenti entrambi
i driver nella fase Z. Modello senza estrazione di mutua, riflessioni,
discontinuità di ritorno, packaging distribuito o misure del MAC.
[Riferimento stackup del progetto](../../experiments/phy-power-parallel/usb-ddr-stack-simulation.json)

Estratto a 400 ns, 0,60 pF di mutua, rilascio a 20 ns e t6 a 60 ns.
Gli strati interni scambiati hanno gli stessi parametri elettrici
assunti e danno gli stessi numeri.

| Topologia | Setup / hold scrittura (ns) | Setup / hold lettura (ns) | TA alto (ns) | Disturbo (mV) |
|---|---:|---:|---:|---:|
| In linea, F.Cu | 187,87 / 190,04 | 327,52 / 0,00 | 136,88 | 121,75 |
| In linea, interni | 187,63 / 190,08 | 327,13 / 0,00 | 133,38 | 109,16 |
| Derivazione, F.Cu | 187,91 / 190,00 | 327,55 / 0,00 | 136,81 | 127,50 |
| Derivazione, interni | 187,73 / 190,00 | 327,24 / 0,00 | 133,94 | 119,97 |

A 400 ns, per la derivazione, il limite RC per setup e recupero TA è
68,01 pF e 680,09 mm sul fronte, oppure 67,55 pF e 671,46 mm con un
PTH nel ramo. Queste lunghezze sono l'estrapolazione della formula RC a
mutua fissa. Limitando il modello a un volo di andata e ritorno entro
il 20% di un fronte ipotizzato da 1 ns, il dominio utile scende a
**1,41 pF / 14,08 mm** sul fronte e **1,64 pF / 12,39 mm** con un PTH.
I rami confrontati, 0,71 pF / 7,09 mm e 1,23 pF / 8,28 mm,
ricadono nel dominio del modello. A 80 ns nel caso con mutua 0,60 pF
nessuna topologia supera il recupero a livello alto nemmeno
con rilascio al fronte discendente. Con t6 a 300 ns e il periodo a
320 ns resta un margine di setup in lettura di 7,13–7,55 ns.

I minimi di setup e hold del MAC e il ritardo massimo di rilascio
del RK3562 non sono stati confermati. Nel caso interno a 400 ns, a 0,60 pF
di mutua e con la soglia TA sopra, un rilascio effettivo fra **153,38
e 153,94 ns** dalla discesa separerebbe le due topologie: oltre
153,38 ns si esaurisce il margine in linea, fino a 153,94 ns
rimane margine per la derivazione. Sul fronte la soglia passa
da **156,81 ns** per la derivazione a **156,88 ns** per la pista in linea.
Il setup massimo del MAC, nel caso interno a 320 ns e t6 a 300 ns,
è **17,13 ns** in linea e **17,24 ns** su derivazione. Un requisito
di hold del MAC maggiore di zero richiede un limite minimo
garantito sulla variazione del dato al pin di ricezione.
Questi intervalli sono soglie del modello per decidere fra le
ipotesi. La configurazione MDC e gli istanti effettivi del
controller restano da confermare prima di scegliere la topologia
e qualificare un percorso.
