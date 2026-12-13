# RX2 fra U8 e U6

**157 aperture su 142 reti.** PCB SHA-256 `ea78e7138076a85fae212d90a9c4d5eba1510b8074250b9c4c63b1c81a9ed879`. Padre `af301d3ee0aa80298af52fe63a73022fbb6e6bd3100de69a6e2dee81f9f6762c`, adottato in `aea6361cde615433b1686e2de29fe29285bb92aa`. Manifest `layout-auto-159-af301d3e.json` SHA-256 `9f4098381b06819a23d7642766b83753fc55bc2cb66ab5566779f1ce6b0178cd`.

Replay dalla root con TMPDIR impostata e PHOENIX_REGISTRY sul registro

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rx2-mux-sud.sh

## Collegamenti e costi geometrici

**J1.A11, U8.4 e U6.19** formano il gruppo P. **J1.A10, U8.5 e U6.18** formano quello N. Invariati J1 e U8. Il varco con il mux fisso era bloccato dalla via di TX2_N e dalle riserve AON. U6 scende di 0,276 mm, C601 e C602 salgono di 0,10 mm e C1663 di 0,64 mm. Le quattro uscite sfalsate permettono di usare In2 per TX2 e In3 per RX2. Restano aperti i percorsi a valle del mux verso il SoC.

| Lunghezze degli assi in mm | P | N |
| --- | ---: | ---: |
| RX2 da J1 alla via presso U8 | 6,202949 | 5,862391 |
| Ramo B alla protezione | 0,811800 | 1,152357 |
| Da J1 a U8 | 7,014748 | 7,014748 |
| Prosecuzione RX2 In3 | 12,648116 | 13,498750 |
| Rientro F sul mux | 1,426000 | 0,915924 |
| Da J1 a U6 su RX2 | 20,277065 | 20,277065 |
| Da J1 a U6 su RX1 | 16,604759 | 16,604759 |
| MUX_TX1 dal condensatore a U6 | 1,765798 | 1,765799 |
| MUX_TX2 dal condensatore a U6 | 20,449166 | 20,449166 |

Esclusi barilotti, componenti e rami laterali dai percorsi verso U6. Su RX2 la prima via serve anche il ramo sul retro verso U8. La seconda riporta al fronte. Gap minimo 0,216 mm su In2 e In3, 0,200 sul fronte. TX2 è più lunga di 2,311 mm lato mux. RX2 ha tratti disaccoppiati e due rami di lunghezza diversa. Le compensazioni sugli assi richiedono qualifica elettrica con stackup, via, condensatori e clamp reali.

## Alimentazione e ritorni

* Il percorso ausiliario da 0,20 mm che attraversava In3 fino al bordo nord lascia spazio a RX2. C1902 si collega alla dorsale In2 anche sul lato ovest con 2,802 mm da 0,68. La dorsale resta da 1,50 mm. Presa locale da 0,50 per C605 e collegamento In3 da 0,30 verso U6.30 e R601. Il collo di U6.30 resta a 0,20. La somma dei tratti VBUS_PROTECTED passa da 116,304 a 78,083 mm, con diversa ripartizione delle correnti. Per C1663 conservati 0,50 sulla linea e 0,30 sul ritorno. ENABLE passa su F. A parità di fori gli anelli attivi passano da In3/B a F/B.
* Confermate 311 vie comuni di massa, nove riposizionate. Le sei sotto U6.31 conservano UUID, centri relativi, diametri, anelli e strati. Anche le due aperture della pasta si spostano solidali al componente. Quei sei fori restano dentro il pad esposto, da qualificare in assemblaggio. Nessun altro foro trattato come parte di quella piazzola.
* Ritorni più vicini su RX2 a 0,709 e 1,091 mm presso U8, 1,446 e 1,739 presso U6. Quattro distanze ereditate aumentano. TX2_P da 0,659 a 1,641 mm, TX2_N da 1,201 a 1,680, ENABLE da 0,711 a 0,761 e MUX_ENABLE_N da 1,576 a 1,589. Questo è il principale costo di ritorno.
* In1 e In4 restano ciascuno in un pezzo, perdita 1,664120 e guadagno 1,505093 mm² per piano. Zero area scoperta oltre gli antipad propri sui 190 oggetti piani modificati. Su 29 intersezioni con la perdita, l'unica con area scoperta pregressa è 94ba8e7 su VBUS_RAW. Il taglio numerico di 0,0026595 µm² ricade negli antipad. L'area esterna pregressa di 3.186,8720195 µm² coincide in entrambe le sottrazioni geometriche. Verificate le proiezioni di 274 oggetti delle coppie, 361 inclusi i servizi sul selettore più sei tratti della variante.

## Riserve e prove

Rimangono 34 µm fra i courtyard U6 e C606, 40 fra i condensatori TX1. Trenta controlli degli inviluppi AON, con gli estremi fissi. Margine nullo oltre i 200 µm al passo di U6, anche per il ramo 0816832. Per l'allargamento centrale da 0,32 su 1,21 mm con traslazione di 0,05, l'inviluppo controllato da y21,98 a 23,19 conserva altri 22,496 µm. Non è stato applicato il rame dei rami Mac. Restano 6,108 µm per 0cbdbfa e 11 per b6b1607. Sul Gerber 1,577 µm residui presso la massa vicina a C1663, 2,502 alla via VBUS e 4,172 alle due via presso U8. Fra pista e foro 6,768 µm extra, fra fori 201,577 oltre i 250. Anelli da 125 µm o maggiori. Escluso il proprio pad termico, la distanza aggiuntiva foro–SMD minima è 35,840 µm oltre 100 per la stessa rete e 82,950 oltre 250 per un'altra rete. Foro verso rame dei piani da circa 0,499 µm oltre la regola.

Ricaricati 2.008 pad, 1.051 coppie ereditate, due nuove, 891 controlli locali e le quattro coppie del selettore. Gruppi da 444 a 442 per le sole unioni dichiarate. Quattro tagli doppi e due singoli con controllo della partizione. Nessuna aggiunta o rimozione nelle 121 firme via_dangling per UUID, XY, tipo e gravità. Marcatori delle aperture registrati a parte. Esportati Gerber e forature, 76 misure ulteriori sul retro del selettore e 52 prove di erosione. Conservati progetto, librerie, regole e keepout. Rimangono da qualificare SI, ESD, corrente, termica, CAM e assemblaggio.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Misure](margini.json)
