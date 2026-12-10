# SECTION-PERIPHERALS — UART di espansione

Disposizione: sospeso prima di modificare il rame. Base del registro
`1fd3708b820c3c32a7a047d4c63f787110ffe9f8`, feature di partenza
`eabbca640cad86f06ae032541f195a9b49ebf339`. SHA-256 del PCB C1612+R1503
verificato dal blob Git:
`4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`.

| Rete | U1, F.Cu (mm) | J3, F.Cu (mm) |
| --- | --- | --- |
| EXP_UART_TX | Y26 (49,00; 23,00), `ed694342-86c9-415e-a12e-1b682eabea8b` | 25 (68,50; 1,145), `edf8615c-85a1-40f7-81ff-e2e0cb37a179` |
| EXP_UART_RX | Y25 (48,50; 23,00), `8ed48c7a-32f8-4730-a15f-9f792b583a5e` | 26 (68,50; 3,855), `69f12d08-a23c-4ed4-bfaf-49ba8627948f` |

Sul padre i soli oggetti di rame delle due reti sono i quattro pad fissi.
Non ci sono piste o vie dedicate da spostare. L'ipotesi va quindi verificata
come posa congiunta di **nuovi** lanci sui soli TX/RX, da siti esterni
indipendenti verso i pad, con i colli su F.Cu, le dorsali su strati di
segnale e la proiezione delle transizioni verificata su tutti gli strati.
In1/In4 sono riservati ai piani e al refill.

Le quattro prove storiche `exp_uart_{tx,rx}-{one-via,dual-launch}-islands.json`
sul padre 7623e79a registrano zero coppie. Il candidato TX storico sul padre
304 chiudeva la rete, ma la deviazione del rail e il via intermedio lasciavano
0,492430 mm² di perdita di riferimento sul segmento +1V1_LPDDR4 In3
`6c28961c-e8d9-4413-bb68-88d821d889d3`. Il DRC e le continuità passavano,
mentre i ritorni impedivano l'adozione. Non ripetere quella deviazione.

I lock SECTION-PERIPHERALS e zona-sezione-PERIPHERALS appartengono a
codex-mac. IO e zona-U1-escape appartengono a codex-root. Il branch storico
IO è fermo a 13232d7f e il relativo worktree è assente. Il predecessore
Ethernet aveva consegnato 7d137bfd, ma il commit 1fd3708b ha riaperto
SECTION-ETHERNET a phoenix-server per una nuova prova di fanout.
Il lock storico zona-U1-escape copre tutti gli strati del corridoio verso U1
e il registro della nuova sessione Ethernet non quota né delimita per UUID
il fanout attivo. La delega del titolare storico sui due pad non basta a
provare l'assenza di intersezione della finestra di lancio con quella sessione.

Per riaprire, acquisire dal titolare Ethernet la finestra effettiva XY,
strati e UUID, oppure la sua disposizione di fine scrittura. Quotare nel
registro le finestre UART, incluse le proiezioni degli antipad, e verificare
che siano disgiunte dai lavori attivi. Eseguire prima la verifica congiunta
delle coppie di siti e dei ritorni. Salvare separatamente un eventuale
singolo collegamento che superi refill/reload, DRC differenziale, 921
continuità pregresse e quattro controlli USB.

Nessun nuovo replay CAD. Coppie di via sul padre corrente non misurate.
Zero chiusure candidate e zero adottate. Il saldo del checkpoint resta
287 aperture su 189 reti. La prova I²C resta chiusa con eabbca64.

## Ripresa dopo la sospensione Ethernet

Il registro `8eab5b13` autorizza solo le finestre di lancio U1
(x47,8–51,0, y22,2–25,2 mm) e J3 (x67,7–70,5, y0,5–5,4 mm).
F.Cu per il collo, In2/In3/B.Cu come strati di uscita, proiezione PTH
sui sei strati e In1/In4 solo per refill. Restano fissi i quattro pad
identificati sopra e tutti gli oggetti di rame esistenti. Il server ha
consegnato Ethernet in `a1740bc68`; Storage è tornata attiva in
`4b4879bc`. I suoi lanci U1 censiti in `e948e054` sono a y17–19 mm;
la delega C2/C4 è a x29–39, y5–15. Le riserve J3 GND e 5 V
terminano a x66,25. La verifica di disgiunzione vale per queste finestre
locali. La dorsale richiede un perimetro proprio verificato.

### Esito dei lanci coordinati

Lo [screening riproducibile](screen_local.py) riusa le maschere del router
KiCad del progetto sul padre corrente. L'ipotesi prova siti a sud dei pad
U1 e a est dei pad J3, con ingombri di pista e proiezioni PTH interamente
nelle finestre. Per ogni pad il cammino F.Cu è calcolato come regione
raggiungibile bidirezionale, poi incrociato con i siti PTH Ø0,45/0,20 mm
e con gli strati di uscita. Il controllo include anche tutti i siti
indipendentemente dalla direzione di uscita. Risoluzione 0,025 mm.
Il confronto fra i due lanci esclude siti con interasse inferiore a
0,65 mm prima di qualsiasi verifica di interferenza fra le piste.

| Larghezza collo (mm) | Guardia ritorno (mm) | Celle F.Cu U1 TX / RX | Celle F.Cu J3 TX / RX | Coppie PTH U1 / J3 |
| --- | --- | --- | --- | --- |
| 0,20 | 0,70 | 234 / 202 | 53 / 2624 | 0 / 0 |
| 0,10 | 0,70 | 1360 / 356 | 359 / 3357 | 0 / 0 |
| 0,10 | 0 | 1360 / 356 | 359 / 3357 | 0 / 0 |
| 0,0762 | 0 | 1543 / 1537 | 437 / 3555 | 0 / 0 |

Il [risultato](screen-local.json) conta zero siti geometrici PTH in
entrambe le finestre anche senza guardia aggiuntiva. Restringere il
collo amplia l'accesso superficiale senza liberare un foro. È un esito
dello screening discreto con rame fisso, delimitato dal perimetro e dalle
regole del modello. I lanci TX/RX non avevano rame dedicato da riposare.
Lo screening esclude la deviazione del rail del vecchio TX e non
richiede di toccare alcun ritorno. Nessun delta di rame da salvare o
unione separabile. Saldo candidato e adottato: zero. I²C resta chiusa
come attività di prova in `eabbca64`.

### Verifica e condizione di riapertura

Il [replay](replay-parent.sh) con KiCad 10.0.7 ricarica una copia dopo
refill. SHA-256 invariato, sette record zona identici, 121 firme DRC
tipo/severità/UUID/XY, 287 aperture su 189 reti, 921 coppie pregresse
e quattro USB sul combinato. Il ratsnest ha scelto 40 estremi alternativi
a parità di PCB e conteggi per rete. [Risultato del replay](parent-replay.json).

Riaprire con una finestra d'uscita allargata quotata e disgiunta che
mostri almeno un sito PTH raggiungibile per un candidato separabile,
oppure con una posa interamente F.Cu verso un corridoio autorizzato.
Se il sito richiede spostare ostacoli, occorrono gli UUID e l'assenso
dei titolari, con ripristino esplicito di ciascun ritorno. Per la coppia
servono due siti indipendenti e un corridoio continuo su strati di
segnale. Le riserve storiche e il PCB adottato restano sotto i rispettivi
titolari.
