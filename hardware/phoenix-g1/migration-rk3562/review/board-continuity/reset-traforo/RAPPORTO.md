# RESET_N fra U1.1P12 e U4.67

**127 aperture su 116 reti.** Un solo collegamento nuovo, dal pad di U1 al ramo già connesso a U4.67. SHA-256 del PCB `0813e5e544f4c39ee64372a7a43994f2d50588b725bc4fd89e64787c377366be`.

Il padre è reset-ponente, adottato in `0ece1d0921157f4645ce6a4cca5066a3e4f46107`. Verificati i 20 file, PCB `56a6e1f22706ca9dfe16362235c1a8c41b8a48991286c1206a081160daca05dc` e manifesto `layout-auto-128-56a6e1f2.json` con SHA-256 `cea496047d2a48fd13e55854c5575c363d37d92ed15e40c8df8a985d0d3c5282`.

Per riprodurre dalla radice con TMPDIR impostata eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-reset-traforo.sh

Il replay estrae dal registro il progetto, i riferimenti storici, le librerie e il padre. Applica le azioni in µm a una copia, ricalcola le zone e ricarica PCB e selettore in KiCad 10.0.7+dfsg-1. Confronta per byte il PCB, il progetto, le regole, la tabella delle librerie e le prove numeriche. Verifica gli oggetti DRC separatamente dai campi di esecuzione.

## Percorso e ritorno

| Strato | Arrivo in mm | Sviluppo in mm | Via di massa comune in mm |
|---|---|---:|---:|
| F | 45,234 · 25,080 | 1,284922 | 1,897623 |
| In3 | 44,949 · 29,565 | 4,744162 | 0,651007 |
| In2 | 45,580 · 31,281 su 92dd7489 | 1,828337 | — |

Aggiunti 7,857421 mm a 200 µm e due fori passanti da 450/200 µm con anelli sulle facce collegate. La distanza dell'estremo dall'asse del ramo è 0,268915 µm. Il rame regge un'erosione di 99 µm da 1P12 alla prima via, fra le due vie e fino a entrambi i lati della derivazione su In2.

Rimangono 333 vie GND comuni a In1 e In4. Fra le 604 transizioni delle altre reti già presenti, quattro distanze minime alla massa aumentano, con lo stesso ritorno più vicino. Per VCCA1V8_IMAGE 1,690923 → 1,697560 mm, SCL 0,927324 → 0,933114 mm, CLK 1,001267 → 1,013679 mm e MOSI 1,883215 → 1,905645 mm. Sono distanze geometriche.

## Adattamenti verificati

- Trasferita la via 6f8696a2 di VDDA_0V9 a nord di 1M10, in 44,065 · 22,365 mm, conservando gli anelli su F, In2, In3 e B. La via VCCA1V8_IMAGE va in 42,703 · 22,735 mm. Il contatto 1M9 regge ancora 99 µm. Fra 1M7 e 1M8 il raggio passa da 108 a 114 µm.
- I limiti locali di erosione scendono da 121 a 91 µm fra 1L9 e 1L10, da 122 a 118 µm per 1R12 che ora ritorna da 1P13 e da 145 a 125 µm fra 1J10 e 1K10. La sezione di 1P11 rimane 249 µm. Su 1L10 il tratto da 300 µm finisce con un raccordo da 200 µm. Questi limiti descrivono il rame pieno incluso il pad.
- Sul retro cambiano le pose di C1601, C1606, C1625, C1629, C1630, C1632 e C1638. Il ramo vivo di C1629 passa da 0,666968 → 1,256203 mm. Il suo ritorno da 350 µm arriva alla via 862f19d9, con lunghezza 1,252182 → 3,564132 mm. I tagli di 11aef815 e 24b494d6 conservano la risposta del padre. Il tratto terminale condivide rame con il ritorno vicino a C1682.
- La somma del rame VDD_CPU passa da 104,305303 → 106,332269 mm. L'ingresso di C1606 conserva 800 µm e i vettori originali di 08a0f68f e 3b1f257f, traslati insieme al pad. Verificata anche la prolunga, interrompendo separatamente i due nuovi tratti. Il ritorno di C1606 da 500 µm passa da 1,683120 → 0,979975 mm.
- +1V1_LPDDR4 mantiene il tratto frontale e le due larghezze di 900 e 940 µm su In2 dopo il tronco da 1.400 µm. Gli sviluppi locali sono 2,494775 → 2,574220 e 2,491024 → 2,549446 mm. Conservati i raggi di 499 µm sulla distribuzione Wi-Fi da L2201.2 a C2204.1.
- CLK, SCL e CS0 restano da 200 µm su In3 nel passaggio liberato. MISO passa da 96,707594 → 96,822151 mm, CS1 da 94,895995 → 94,666241 mm. I rami successivi alla prima via sono immutati. Confermati i percorsi MDI, GPIO2, GPIO3, UART TX e ETH_RESET_GPIO_N.

## Ricarica e tagli

- I 2.008 pad controllati passano da 413 a 412 gruppi, con la sola fusione dichiarata. Verificati 1.082 collegamenti precedenti e quello nuovo, 2.624 controlli in tutto. I 11 tagli distinti sul ramo RESET_N ripristinano ogni volta la separazione originale.
- `drc-delta.json` conserva tipo, gravità, UUID e posizioni di tutte le 121 firme via_dangling. Nessuna aggiunta o soppressione. Fra le linee di collegamento aperte ne escono 42 e ne entrano 41. Cambia il riferimento scelto da KiCad su altre reti. Per distinguere questo effetto da una rottura, `verifica.json` confronta il conteggio di ogni rete e la partizione completa. Parità delle quattro coppie del selettore, 127 aperture residue e 121 firme anche nella copia USB.
- `tagli.json` riporta 16 prove mirate e 3 confronti del banco PHY, 367 confronti di interruzione, di cui 210 ereditati e 7 con le serie sostitutive. Ogni ripristino ricontrolla la partizione completa e l'insieme degli UUID. I tagli 4fbdd3f1 e b9b1ce89 lasciano ora C1606.2 collegato alla massa, a2fec0d7 conserva C1630.1 e 1ab8478e conserva 1R12 a massa isolando solo 1P11. Verifica puntuale delle quattro differenze e interruzione congiunta dei percorsi aggiuntivi.
- Fra le calotte della prolunga di C1606 rimane contatto dopo la rimozione del tratto da 669,337346 µm. Il taglio dell'altro tratto, quello congiunto e la cancellazione di tutto l'ingresso riproducono il distacco di C1606.1 sul padre. I tratti originali da 800 µm sono provati anche singolarmente.
- Ripetute 391 prove di sezione, 25 su percorso aggiornato. In tutto 568 prove geometriche, con le misure aggiuntive in `vincoli.json`. Le erosioni documentano la continuità del rame per il raggio indicato, senza garantire corrente o temperatura.

## Piani di riferimento

Sulle zone riempite la perdita e il guadagno ammontano a 1,782920 e 1,029746 mm² su In1, 1,782920 e 1,029745 mm² su In4. Esaminati i 34 e gli 11 oggetti incrociati. Confrontate 1140 proiezioni identiche sul PCB e sul selettore, partendo da 947 precedenti. Quattro oggetti rimossi sono sostituiti dai nuovi percorsi. Nessuna nuova area scoperta oltre gli antipad della stessa rete sul rame variato.

Per 1M10 i nuovi 8.904,605115 µm² grezzi ricadono nell'antipad proprio. L'area esterna passa da 12.412,970978 a 2.682,276563 µm², quella MDC da 172,529569 a 150,937117 µm². Wi-Fi invariato a 971,892674 µm², pur con una differenza grezza di 0,009134 µm². Per tutti e tre la differenza diretta e quella fra poligoni ritagliati separatamente danno entrambe zero area esterna aggiunta. Restano le finestre pregresse registrate in `margini.json`.

## Margini geometrici residui

Distanze minime in µm oltre la soglia applicabile, dopo le modifiche a 202 tratti, 17 vie e 14 land. Sono margini nominali digitali.

| Misura | Residuo µm |
|---|---:|
| Pista verso rame / foro | 0,813087 / 1,606065 |
| Pad verso rame / foro | 1,301851 / 1,803083 |
| Anello verso rame estraneo | 0,499747 |
| Foro verso rame, confermato da Excellon | 0,498995 |
| Foro verso land / foro | 0,884949 / 3,795108 |
| Anello oltre 100 µm | 25,000000 |
| Courtyard fra C1631 e C1632 | 7,306000 |
| Via di bordo GPIO2 già presente | 0,180000 |

La verifica delle riserve lascia 13783,111006 e 10345,590800 µm dalle finestre G9 e T9, 28835,000000 µm da AON ovest, 20589,439072 µm dalla riserva di H8105. Conservati F10, via sotto U5.41, quattro assi AON, otto ingombri futuri a 5 V con minimo 2281,330986 µm, rete RF e antenna. Ripetuto il controllo TP11 nelle tre pose. Resta la sovrapposizione pregressa di C432 nell'inviluppo della piastra TIM.

Restano 127 aperture, 121 vie segnalate e margini anche inferiori al micron, in particolare 6f8696a2 verso rame e b18a4eed sull'anello. L'allungamento di C1629.2 e il tratto condiviso richiedono valutazione di impedenza. Mancano qualifica DFM e di assemblaggio, verifiche elettriche, SI/PI, timing, portata e termica. Candidato per integrazione del layout.
