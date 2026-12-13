# RX1 tra le due file di J1 e U7

**161 aperture su 146 reti.** PCB SHA-256 `9aa78d4368bd29ba203cc09fb62900ab45b2623f85fee736f458f646cf9a8014`. Deriva dal PCB TX1 `105a1786fe1b756c216adb70ff5ac413149dafc5d769c15f346ea5308ec6cd6b`, adottato in `05616e6683f8d4695e806d90715320981c9c9a02`. Manifest `layout-auto-163-105a1786.json` SHA-256 `63cc7f6eedf650a0443eadec2c73feb865f5858ee4dd60c2aaf71d102cdb0f14`.

Dalla root, con TMPDIR impostata e PHOENIX_REGISTRY sul registro, eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-rx1-u7-ponte.sh

## Percorso verificato

**J1.B11–U7.4 e J1.B10–U7.5** ora sono continui. Le due aperture verso U6.15 e U6.14 restano. Scartata la fuga a ovest, che incontra la keepout di J1 da x0 a 5,63 e y16,30 a 23,70. Le via da 0,45/0,20 mm passano fra le file. U7 si sposta di 35 µm a est e 20 µm a sud. Restano fermi J1, U6, U9, i condensatori TX1, la coppia RX2 e le due via VBUS a sud. I quattro ritorni di segnale più vicini alle nuove transizioni sono a 0,654 e 0,717 mm per P, 1,333 e 1,390 mm per N.

| Assi delle piste RX1 in mm | P | N |
| --- | ---: | ---: |
| J1 alla via | 1,132166 | 1,027968 |
| B.Cu | 4,462539 | 4,989708 |
| Via a U7 | 0,756824 | 0,333853 |
| Totale senza barilotti | 6,351528 | 6,351528 |

Gap minimo fra le piste RX1 pari a 0,200929 mm su F e 0,205271 mm su B. Le lunghezze fino al clamp coincidono. Le ultime due derivazioni differiscono di 0,423 mm e la prosecuzione da quelle via verso U6 richiederà un nuovo bilanciamento. Il lancio TX1 utilizza 0,20 mm anche al posto delle sezioni da 0,25 e 0,30. Gap minimo 0,211536 mm su F e 0,259619 mm su B. J1 alla prima via misura 2,986704 mm e il ramo al clamp 0,700208 mm per ciascuna polarità. Il lato B e la parte da lì fino al mux sono invariati. Variazioni di larghezza e accoppiamento da portare in qualifica SI.

## Margini e ritorni

* **Alimentazione.** Restano due fori VBUS da 0,30 con anello da 0,15 e i collegamenti da 0,30 sul fronte. Il tronco In2 da 1,50 arriva fino a (6,105 · 18,680). Il ramo verso A4 e B9 si restringe prima della fila intermedia. Le spalle misurano 1,10 e 0,84, il passaggio da 0,62 è lungo 1,062 mm, poi 0,73 e 0,96 con altri 0,259 mm da 0,62 alla seconda via. Raggi di erosione di 749 µm sul tronco, 309 sul collegamento alle due via, 149 sul fronte. La somma geometrica lunghezza/larghezza dei segmenti In2 sostituiti passa da 4,324 a 6,351 quadrati. È un costo per il rame del ramo. Corrente, caduta, riscaldamento e ripartizione tra le via restano da verificare.
* **Riferimento.** Confermate 309 vie di massa comuni. Due spostate, presso B12 e U7. Tre distanze dalla massa aumentano. Per VBUS da 1,690 a 2,060 mm e da 1,320 a 1,379 mm, per CC1 da 1,205 a 1,463 mm. Le altre via pregresse mantengono o migliorano il valore. In1 e In4 in un pezzo ciascuno, con 2,038687 mm² persi e 0,480924 recuperati per piano. Zero area scoperta oltre gli antipad propri sugli oggetti modificati e sui 38 intersecati dalla perdita. Verificate le proiezioni delle coppie anche con il selettore, 152 oggetti inclusi i percorsi ausiliari. Le sezioni di segnale sottoposte a erosione mantengono un raggio di 99 µm.
* **Tolleranze strette.** Margine nullo oltre i 200 µm ai passi fissi e all'ingresso di VBUS presso A3. Sul Gerber rimangono 0,195 µm presso il ritorno di B12, 0,930 fra le piste di RX1 e 0,998 fra D+ e CC1. Sul foro di U7.5 sono disponibili altri 9 µm oltre i 100 di studio verso la piazzola della stessa rete. Tra fori restano 204,007 µm oltre 250. Foro verso rame dei piani da circa 0,499 µm oltre la regola. Anelli da 125 µm. Minimo courtyard 95 µm verso U9. Ventitré inviluppi AON controllati, minimo 10 µm oltre la regola.

## Controlli

Il replay riempie, salva e riapre il PCB. Confrontati 2.008 pad, 1.047 coppie ereditate, due nuove, 828 controlli locali e le quattro coppie del selettore. Gruppi da 448 a 446 solo per le due unioni, tre tagli doppi e due singoli. Nessuna aggiunta o rimozione nelle 121 firme via_dangling per UUID, XY, tipo e gravità. Marcatori delle aperture registrati separatamente. Progetto, regole, librerie, keepout e riserve conservati. Rimangono da qualificare impedenza, skew elettrico, ESD, alimentazione, CAM e assemblaggio sotto J1.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Misure](margini.json)
