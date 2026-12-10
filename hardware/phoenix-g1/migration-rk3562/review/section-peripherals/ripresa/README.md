# SECTION-PERIPHERALS · ripresa sospesa

Padre C1612/R1503, SHA-256 `4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2`. Saldo **287 → 287 aperture su 189 reti**. Zero chiusure nette e zero adozioni. Si riusa la copia privata della prenotazione codex-mac, con il subentro parziale già registrato in `a835f79a`.

## U10 e pull-up

Il [tentativo precedente](../README.md) teneva fissi U10 e i pull-up. La nuova verifica proietta una rotazione di 180° attorno a (60,00; 22,00) mm. In quella posa SCL passa sul lato est, ma SDA sul lato ovest. Inoltre D1 di +5V_MAIN passa da (60,60; 21,60) a (59,40; 22,40), sulla sede attuale B4 di GND. Anche i land CPU_SW cambiano sede. Una traslazione dell'intero package sposterebbe gli stessi land alimentati. Cambiare la posa dei soli pull-up lascia invece invariato lo strozzamento all'uscita di U10. La proiezione è uno screening a rame fisso, senza modifica del footprint. [Coordinate e UUID](geometria.json)

## Raccordi locali isolati

Due prove indipendenti in F.Cu, senza vie, con piste e clearance da 0,20 mm su griglia da 25 µm. Ciascuna rimuove soltanto il proprio segmento diretto tra serie e pull-up e lo ricostruisce con un percorso alternativo. SDA R415.1–R417.2 ripete il controllo positivo precedente a griglia più fine. SCL R414.1–R416.2 verifica separatamente il secondo ramo. Entrambi erano già chiusi sul padre. I collegamenti dei resistori serie a U4 e le due aperture verso U10 sono conservati. Il confronto dopo refill e reload dà 121 firme DRC identiche per tipo, severità, UUID e XY, piani di massa identici e 921 coppie pregresse. Il selettore ricostruito e ricaricato verifica per ogni delta 921 coppie di layout e quattro USB. [Perimetro](perimetro.txt) · [Delta e confronti](confronto.json)

Per ripetere nella copia CAD ridotta con KiCad 10.0.7, librerie del padre e fixture USB della revisione, eseguire `bash <directory-di-questa-nota>/verifica.sh <directory-output>` dalla radice della copia. Lo script usa il router e il verificatore USB del progetto. Il router assegna nuovi UUID a ogni esecuzione. Il confronto verifica geometria, perimetro, riempimenti, DRC e continuità sul PCB ricaricato.

Il riesame dell'[inventario](../inventario.json) lascia il display senza aperture LCD. Espansione, comandi e GND aperti arrivano ai domini esclusi U1, U4/POWER o U8001. Il quarzo richiede un loop compatto, budget di carico e verifica d'avvio nella sua finestra coordinata. Per riaprire I²C serve un corridoio d'uscita SDA/SCL con U10 e alimentazioni fissi, oppure una delega coordinata sui soli oggetti di fanout necessari presso U10, con identificazione per UUID, finestre e consenso del titolare POWER. Verificare sempre riferimento di ritorno, capacità del bus e margini di salita insieme al replay. I raccordi isolati restano prove diagnostiche.
