# DFM-PANEL-TAB-ROUTING

**Studio completato. Quattro linguette fresate incompatibili con i vincoli del lotto.** Il piano GND In1.Cu a y = 40 mm impone un tratto continuo di bordo da conservare. Anche y = 0 mm fallisce nelle due disposizioni provate. Sul PCB LCSC restano 289 collegamenti minimi aperti su 189 reti, con zero chiusure.

## Prenotazione e base

La riga «In lavorazione» sul worktree `hardware`, il riferimento locale `origin/hardware` e la prenotazione `phoenix-server` coincidono con il commit di prenotazione `fc0e6b3cd15eb22ccb05eb2539938a0fabda1ca7` sul padre `fd4800a53631a3b3e2d3f24506f9ff9279fb051f`. L'autorizzazione riguarda il modello in sola lettura. Il codice legge una copia temporanea del PCB, verifica i file di origine per hash e usa gli ingombri quotati già ricondotti allo stesso PCB. PCB adottato, registro e lock sono rimasti intatti.

| Risorsa | SHA-256 |
| --- | --- |
| Manifest LCSC | `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` |
| PCB LCSC | `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255` |
| PCB padre del manifest | `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0` |

## Prova del limite

Il contorno Edge.Cuts è il rettangolo 90 × 40 mm. Per la fresa Ø2,00 mm e l'errore radiale di 0,10 mm il raggio garantito di asportazione è 0,90 mm e l'inviluppo massimo arriva a 1,10 mm. Un punto del bordo da liberare deve quindi trovarsi a distanza ≤ 0,90 mm da almeno un punto della traiettoria. La traiettoria deve nel contempo distare ≥ 1,40 mm dal rame. Per disuguaglianza triangolare, qualunque punto del bordo con rame a distanza inferiore a 0,50 mm deve restare intatto. Il vincolo vale anche per traiettorie curve o oblique.

Il programma proietta i segmenti reali dei poligoni riempiti nella fascia di profondità 0,499999 mm per ottenere una stima per difetto del bordo che deve restare intatto.

- A y = 40 mm, In1.Cu impone la conservazione continua di x = 0,250500–89,749500 mm, per 89,499 mm. Due linguette separate richiedono un varco fresato. Coprire quel tratto con una linguetta sola richiederebbe almeno 89,499 mm utili, ossia 86,499 mm in più della soglia di una linguetta, e lascerebbe in totale appena 0,501 mm per estremità e altri attacchi, prima ancora di considerare i raggi della fresa.
- A y = 0 mm, In1.Cu e In4.Cu impongono almeno cinque intervalli intatti. Il più lungo è x = 27,353932–69,302565 mm. I piccoli intervalli tra le proiezioni sono soltanto limiti superiori allo spazio potenzialmente disponibile.

Nei tratti in cui il piano arriva a 0,2505 mm dal bordo, per toccare il bordo con certezza la traiettoria rettilinea deve stare al massimo 0,9000 mm fuori scheda. Per lasciare 0,30 mm al rame deve stare almeno 1,1495 mm fuori. La differenza di **0,2495 mm** è il minimo locale da discutere col pannellizzatore. Una guida con faccia interna a 2,2495 mm dal bordo permetterebbe in teoria di arretrare il centro fresa fino a 1,1495 mm, con tangenza alla guida. Serve un distacco strettamente maggiore per avere gioco positivo. In quella posizione resta però un lembo continuo di almeno 0,2495 mm nel caso di minima asportazione. Il solo distacco delle guide non risolve il vincolo. Per mantenere lo stesso scenario di fresa e margine occorrerebbe un arretramento locale del rame ad almeno 0,50 mm nei tratti da liberare, oppure un processo del pannellizzatore che formi il bordo con un bilancio diverso e documentato.

## Ipotesi a confronto

Per ogni lato sono stati modellati tre percorsi orizzontali con ingresso verticale, attacchi interrotti su due linguette e guide esterne. Gli estremi del percorso distano almeno 1,10 mm dai nuclei rettangolari delle linguette. Le quote degli attacchi riportate qui sono nuclei conservati, in mm, con Y tra il bordo e la faccia interna della guida. Nessuna ipotesi supera insieme i due criteri di separazione garantita e distanza dal rame.

| Prova | X a y = 0 | X a y = 40 | Centro fresa fuori bordo / distacco guide | Margine rame minimo su entrambi i lati | Lembo con raggio minimo |
| --- | --- | --- | --- | --- | --- |
| Due nuclei da 3 mm | 12–15 / 74–77 | 15–18 / 70–73 | 0,90 / 2,10 | 0,0505 | 0 |
| Nuclei spostati, larghezza 6 mm | 21,5–27,5 / 60,5–66,5 | 29,5–35,5 / 53,5–59,5 | 0,90 / 2,40 | 0,0505 | 0 |
| Tangenza nominale | 23–26 / 62–65 | 31–34 / 55–58 | 1,00 / 2,40 | 0,1505 | 0,10 |
| Arretramento per il rame | 23–26 / 62–65 | 31–34 / 55–58 | 1,15 / 2,50 | 0,3005 | 0,25 |

Nella quarta prova il gioco dalla guida è 0,25 mm. Il minimo dagli ingombri quotati è 0,965 mm presso J3. J1 ha 15,28 mm e J2 ha 11,905 mm o più. Il minimo conservativo dai courtyard è 0,130 mm e dai fori è 0,445 mm. Le prime due prove intersecano il riquadro di controllo del courtyard F.CrtYd di R201 per 0,120 mm. Il riquadro è un limite conservativo. Per le guide il gioco è misurato alla faccia interna, indipendentemente dalla loro larghezza verso l'esterno. Il controllo riguarda l'inviluppo XY della fresa e i corpi montati alle quote del progetto. Mandrino, attrezzaggio e tolleranze di montaggio non quotate richiedono dati del pannellizzatore.

## Inventario e riproduzione

Il report comprende tutti gli oggetti intercettati dai riquadri conservativi nelle fasce x = 0–90 mm, y = 0–3 e 37–40 mm, più i poligoni riempiti sui due strati di massa. Rilevati 695 e 251 oggetti di rame esclusi i piani, 44 e 24 forature PTH/NPTH incluse le vie e 26 e 25 courtyard frontali o posteriori. I riquadri di pad, piste, vie, fori e courtyard servono da limite conservativo nelle prove rettilinee. La distanza dai segmenti dei piani riempiti e il test di impossibilità usano i poligoni salvati nel PCB. La fila di J3 più vicina arriva a 0,815 mm dal bordo y = 0. TP2.1 arriva a 1,00 mm dal bordo y = 0, TP4.1 a 1,00 mm e TP6.1 a 2,10 mm dal bordo y = 40. J1 e J2 sono stati verificati con le dimensioni maggiorate del progetto ai datum fissi.

```sh
r=hardware/phoenix-g1/migration-rk3562/review/dfm-panel-tab-routing
scratch=$(mktemp -d)
python3 -I -B "$r/audit.py" "$scratch/audit.json"
cmp "$scratch/audit.json" "$r/audit.json"
```

[Report numerico con UUID e traiettorie](audit.json) · [Script](audit.py) · [Quote dei connettori](../mech-connector-envelopes/README.md)

Il DRC salvato del padre LCSC riporta 121 firme e il checkpoint registra 917 coppie di layout più quattro verifiche USB. KiCad CLI e pcbnew non sono disponibili in questo ambiente. La riproduzione verifica geometria e hash, senza rieseguire DRC e continuità. Nessuna connessione è stata alterata e nessun ripristino era necessario. Nessuna prova fisica. Ore effettive non rilevate.
