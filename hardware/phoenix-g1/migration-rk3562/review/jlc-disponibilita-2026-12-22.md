# Phoenix RK3562 · Punto 0 · Disponibilità dei componenti

**22 dicembre 2026, 17:34–17:37 CET. Esito aperto per entrambi i lotti da 2 e 5 prototipi.** Per la variante SE-01, display compreso, 81 codici su 84 coprono il fabbisogno nominale in prevendita. I tre codici critici sono comuni anche alla scheda adottata. Mancano inoltre i codici definitivi di cinque passivi. Nessun componente prenotato o acquistato.

[Tabella completa con codici, quantità per variante, data e fonti JLCPCB](jlc-disponibilita-2026-12-22.csv) · [Confronto del 16 dicembre](jlc-disponibilita-2026-12-16.md)

Per U6, R1201 e Y2002 è disponibile il [confronto delle alternative e delle distinte di prova](pre-ordine-2026-12-22/alternative/README.md). La tabella principale conserva i codici originali.

## Tre verifiche prioritarie

Ogni riga richiede un pezzo per scheda. Le colonne datate riportano la prevendita. La colonna Estero è indipendente e non va sommata alla prevendita.

| Rif. e funzione | Modello e fonte | 16 dic | 22 dic | Estero al 22 dic | Azione prima di cambiare il PCB |
|---|---|---:|---:|---:|---|
| Y2002 · quarzo Wi-Fi | [Epson X1E0000210877](https://jlcpcb.com/partdetail/SeikoEpson-X1E0000210877/C841679) | 0 | 0 | 1 | Un solo pezzo estero copre al massimo una scheda. Verificare tempi per il codice esatto. Per un’alternativa confrontare i pad 3225, 37,4 MHz, capacità di carico, ESR, tolleranza, temperatura e circuito C2008/C2009 con il modulo AP6256. |
| U6 · controllo USB-C e commutazione SuperSpeed | [TI HD3SS3220IRNHR](https://jlcpcb.com/partdetail/HD3SS3220IRNHR/C701817) | 4.352 | 0 | 6 | Verificare prima se JLCPCB può destinare il codice esatto al lotto, inclusi sfridi. Conservare il rilevamento della corrente e la commutazione delle coppie USB nelle due orientazioni. |
| R1201 · limite di corrente USB, U15.7 | [Yageo RT0603BRD07806RL](https://jlcpcb.com/partdetail/YAGEO-RT0603BRD07806RL/C861567) | 0 | 0 | 95 | Verificare disponibilità per il montaggio. Mantenere 806 Ω, 0603, tolleranza 0,1%, 25 ppm/°C, 100 mW e ricontrollare il limite di corrente alle tolleranze estreme in caso di sostituzione. |

Le pagine pubbliche confermano i codici e l’assemblaggio SMT. La data di rifornimento e la quantità effettivamente assegnabile al lotto restano da confermare nel [BOM Tool di JLCPCB](https://jlcpcb.com/parts/bom-tool/). Verificare la quantità raccomandata per il caricamento macchina e gli sfridi. In caso di carenza valutare prima la [fornitura del medesimo codice tramite JLCPCB](https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction).

## Componenti rientrati e componenti a bassa disponibilità

La eMMC [Samsung KLM8G1GETF-B041](https://jlcpcb.com/partdetail/KLM8G1GETF-B041/C499918) passa da zero a 655 pezzi in prevendita. [R1903](https://jlcpcb.com/partdetail/RT0603BRD0747K5L/C136962) passa da zero a 7.142. Il [RK3562](https://jlcpcb.com/partdetail/RK3562/C29779896) scende da 186 a 127 e la [LPDDR4](https://jlcpcb.com/partdetail/H9HCNNN8KUMLHR-NME/C2912103) da 120 a 60. Il [secure element U8201](https://jlcpcb.com/partdetail/MicrochipTech-ATECC608C_MAHDAS/C23291019) ha 19 pezzi in prevendita. Tutti coprono cinque unità sulla carta.

## Cinque posizioni senza modello qualificato

Il circuito di alimentazione accessori contiene cinque componenti 0402 con MPN `UNQUALIFIED`. I candidati seguenti sono già presenti altrove nella distinta e non sono stati assegnati automaticamente. I totali del CSV li escludono.

| Posizioni | Possibile riuso | Quantità aggiuntiva per 5 schede | Verifica elettrica prima dell’assegnazione |
|---|---|---:|---|
| C8101, C8102 | [C52923 · 1 µF, X5R, 25 V](https://jlcpcb.com/partdetail/CL05A105KA5NQNC/C52923) | 10 | Capacità effettiva a 5 V, temperatura e margine ai transitori su ingresso e uscita di U8101 |
| C8103 | [C1532 · 22 nF, X7R, 50 V](https://jlcpcb.com/partdetail/0402B223K500NT/C1532) | 5 | Tempi di salita e corrente di spunto su ADDON_DVDT ai limiti di tolleranza |
| R8102, R8103 | [C25741 · 100 kΩ, 1%](https://jlcpcb.com/partdetail/0402WGF1003TCE/C25741) | 10 | Livelli logici di EXP_GPIO1 e EXP_GPIO0 durante reset e accensione |

## Perimetro e metodo

- **Base adottata** `hdi-sonda1891`, commit `3ca0956f`, SHA-256 `874d82163c1aaff84820c6745aac0c8a0a5e19c1dc3a5e86983ca29627512f85`. Sul PCB ci sono 354 posizioni con codice per 82 codici distinti, più i cinque passivi aperti.
- **Variante SE-01** SHA-256 `0f6c1f082ebd41462d7a23c1c66bd0284d043088b137f5876bc4aeacba137dff`. Aggiunge U8201 e C8201, che porta C1525 da 93 a 94 pezzi. Risultano 356 posizioni con codice per 83 codici distinti sul PCB, più i cinque passivi aperti.
- **DS1** è il codice aggiuntivo in entrambe le configurazioni. Il [display a 13 contatti](https://jlcpcb.com/partdetail/N096-1608TBBIG11-H13/C2890616) figura solo nello schema. La sua disponibilità commerciale lascia da completare il collegamento fisico. Esclusi 14 punti di test, cinque fori meccanici e le varianti USB sperimentali.
- Confrontati i due PCB ricaricati con KiCad e la netlist esportata dallo schema SE-01. Controllati i riferimenti della [distinta storica](bom-batch13-pwr-local-jlc.tsv) e i due nuovi componenti. U8101 usa il codice C2155674 recuperato dal footprint e confermato dal modello. J3, U2, R201 e R8101 presentano differenze di testo nei valori tra PCB e schema da allineare prima dell’export finale.
- Verificata la corrispondenza tra codice e modello per 84 schede prodotto con il [lettore del progetto](../../tools/jlc_public_part.py). Confrontati `canPresaleNumber` con pezzi per scheda × quantità e `overseasStockCount` separatamente. Per tutti gli 84 codici `stockCount` è nullo o assente. I campi grezzi sui minimi sono informativi. La disponibilità per assemblaggio resta aperta fino alla verifica sul lotto reale.
