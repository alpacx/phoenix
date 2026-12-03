# DM0_A lato U2 · deviazione selettiva di CA1_A

La prova cerca l'accesso In3 dalla via DM0_A di U2 al raccordo U1 pubblicato. Mantiene fissi il ramo U1, i fanout, le vie, le riserve DQS, il rail e GND. Un passaggio ottenuto omettendo una sezione di CA1 viene accettato come ipotesi soltanto dopo aver cercato di ripristinare CA1 fra gli stessi due vertici.

Il calcolo parte da PHY_CFG_EXT, SHA-256 `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. La via DM di U2 è a (27,600, 3,800) mm. Il raccordo U1 già misurato tocca la bocca ovest a (34,200, 12,050) mm. Lo script legge l'hash del JSON U1 e ne usa le coordinate, con i due tratti DQS a y = 11,250 e 11,650 mm come riserve separate. [Raccordo pubblicato U1](DM0-U1-ACCESS.md) · [Dati e UUID](dm0-u2-ca1.json)

## Riferimento CA1_A e vincolo di ripristino

La connettività KiCad conferma che U2.J2 e U1.A10 appartengono allo stesso gruppo CA1_A. Tra le vie passanti originali a (26,800, 7,699999) e (41,100, 13,350) mm, CA1 usa 16 segmenti In3 larghi 0,200 mm. Il tratto è lungo **17,869177 mm**. Sul riempimento GND salvato di In4, la mezzeria ha **0,723271 mm** di vuoti aggregati e **0,374697 mm** di vuoto continuo massimo. Per ogni sostituzione di un intervallo contiguo si mantengono le coordinate dei vertici, la larghezza e il resto della catena.

L'analisi prova una griglia da 0,025 mm su x = 22,250–44,250 e y = 0,350–19,500 mm, con segmenti poi verificati geometricamente. Il primo profilo mantiene 0,200 mm verso rame estraneo e 0,250 mm dai fori. Il secondo usa 0,0762 mm verso il solo rame DDR, con gli stessi margini verso rail, massa e fori. Entrambi riservano 0,200 mm da bordo pista alle due tracce DQS proposte.

## Deviazioni In3

| Intervallo CA1 omesso virtualmente | Raccordo DM U2 con margine rame 0,200 mm | Raccordo DM U2 con soglia sperimentale DDR | Ripristino CA1 su In3 |
| --- | --- | --- | --- |
| CA1 intera e fissa | 4,173503 mm residui | 3,972562 mm residui | CA1 originale connessa |
| Accesso U2, (27,300, 7,400)→(29,500, 6,500) | 4,173503 mm residui | 0,770146 mm residui | DM ancora separata |
| Piega centrale, (29,500, 6,500)→(35,850117, 8,942041) | 0,660019 mm residui | 0,531507 mm residui | DM ancora separata |
| Centrale–SoC, (29,600, 6,400)→(39,100, 12,100) | 19,609265 mm di DM | 17,663795 mm di DM | Nessun raccordo CA1 nei due profili |
| Intervallo esteso da (28,500, 6,500) a (39,100, 12,100) | 19,609265 mm di DM | 17,663795 mm di DM | Nessun raccordo CA1 nei due profili |

Con CA1 fissa, i tre segmenti che intersecano la corda residua nel profilo DDR sono `6eb41ca6-eb52-47ee-b571-7752ca8a8046`, `2ca14f9d-80b6-49bf-b461-0d7743438fea` e `32c9a201-db63-4613-8790-cdfcdde3f47c`. La scorciatoia attraverserebbe entrambe le riserve DQS prima della bocca DM. Nelle finestre centrali più larghe, la traiettoria DM aggira a est DQS e torna verso ovest fino alla bocca. Conserva **0,200 mm** dal bordo delle tracce DQS, ma incontra il ramo U1 con una svolta di **148,57°**. È una geometria di isolamento degli ostacoli, con verso di ingresso sfavorevole.

Nel profilo DDR, il tentativo di riunire CA1 presso (39,100, 12,100) si ferma ancora a **5,227392 mm**. La corda residua attraversa LPDDR4_RESETN `96d80d01-a64e-4dda-952e-0fc4185a1981`, due cuciture GND, fanout DDR e il raccordo DM0 già riservato. L'omissione centrale–SoC permette quindi soltanto una traiettoria temporanea DM. Non conserva la connessione CA1 fra le due sfere.

## Innesti alternativi sul raccordo U1

Con CA1 intatta, i tre ingressi alternativi sul raccordo U1 già pubblicato a (38,625, 13,950), (38,350, 13,950) e (36,450, 13,425) mm rimangono a 6,193999, 6,074640 e 5,038911 mm dal nodo raggiungibile più vicino, nel profilo DDR.

Con la stessa omissione centrale–SoC della tabella, due innesti più brevi eliminano la svolta di ritorno alla bocca ovest. Entrambi conservano il gap di 0,200 mm verso le riserve DQS, senza auto-intersezioni della mezzeria. CA1 resta però scollegata in entrambe le configurazioni e il tentativo di ripristino si arresta a 5,227392 mm.

| Innesto sul raccordo pubblicato | DM U2 | DM In3 assemblato | Svolta all'innesto | Vuoto In4 massimo nel DM assemblato |
| --- | ---: | ---: | ---: | ---: |
| (38,350, 13,950) mm | 18,660360 mm | 19,816056 mm | 15,446316° | 0,348326 mm |
| (36,450, 13,425) mm | 16,680254 mm | 19,807149 mm | 25,154978° | 0,348326 mm |

Lo spostamento documentale di tutto CA1 su In2, mantenendo le due vie passanti e cercando un riferimento su In1, lascia **8,428671 mm** residui nel primo profilo e **8,261431 mm** nel secondo. Il ramo da +3V3_IO, il fanout eMMC D0, le piste EXP_GPIO1 e le vie GND delimitano la prosecuzione. Lo screening non trova un percorso da sottoporre a verifica del riferimento su In1.

## Prova inversa · CA1 ricostruita per prima

Su otto guide nel tratto centrale–SoC, **sette** danno una catena CA1 In3 senza auto-intersezioni fra gli stessi due vertici, mantenendo le vie passanti e l'intero resto della catena. In tutti e sette i casi, i vuoti In4 campionati coincidono con il ramo originale, **0,723271 mm** complessivi e **0,374697 mm** di massimo continuo. Le nuove lunghezze CA1 sono fra 17,711992 e 18,493560 mm. La guida (34,750, 12,550) mm non dà una catena ricostruita.

Il miglior avvicinamento DM usa la guida CA1 a (35,000, 10,350) mm. CA1 misura 18,493560 mm, **0,624383 mm** più del rame In3 originale, con il riferimento In4 precedente. DM raggiunge (35,300, 10,000) mm e resta a **2,326478 mm** dalla bocca ovest. La corda residua attraversa sia i nuovi tratti CA1 sia le riserve DQS. Nessuna delle sette deviazioni ripristinate offre l'accesso DM alla bocca ovest o all'innesto selezionato sul raccordo U1 a (36,450, 13,425) mm.

La soluzione geometrica del solo DM presso l'innesto (36,450, 13,425) mm rimane un dato per coordinare i corridoi. La prova non sostiene lo spostamento di CA1 prima che entrambe le connessioni possano coesistere. Mantenere i gruppi CA1, DQS e PWR, il ramo pubblicato U1 e i margini verso i fori in qualsiasi successiva verifica. La continuità di riferimento misurata riguarda la mezzeria sopra i poligoni salvati, con passo massimo di 0,025 mm. Antipad, impedenza, riferimento a larghezza finita, timing CA/CK e sincronizzazione DM/DQS restano verifiche di un futuro candidato.

## Riproduzione

Dalla root del worktree, KiCad 10.0.7 su macOS con NumPy nel Python di KiCad.

```sh
k=/Applications/KiCad/KiCad.app/Contents
p="$k/Frameworks/Python.framework/Versions/Current/bin/python3"
d=hardware/phoenix-g1/migration-rk3562/review/mem-byte-lane-review
scratch=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 "$p" "$d/dm0_u2_ca1.py" > "$scratch"
cmp "$scratch" "$d/dm0-u2-ca1.json"
```

Zero collegamenti chiusi. Il checkpoint del PCB conserva il proprio hash.
