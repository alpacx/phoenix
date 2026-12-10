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
