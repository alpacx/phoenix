# GPU-FEED-LOOP-IMPEDANCE

**Scelta per il prossimo studio di layout.** Dare priorità ad alimentare il tronco direttamente da L402.2, con C1616.1 in derivazione sul tronco. Nel modello a pari larghezza il ramo diretto riduce la caduta DC in entrambi gli scenari di strato. Il vantaggio transitorio si annulla quando C1616 eroga l'intero gradino e il raccordo C1616–tronco è identico. Su geometria reale, la scelta va riconfermata con i criteri qui sotto. Tutte le corde esaminate intersecano rame estraneo, quindi le stime elettriche indicano obiettivi e confronti fra scenari, con zero chiusure CAD.

## Provenienza e perimetro

- Branch `feature/gpu-feed-loop-impedance`, prenotazione `ac51107c2caba5b8c062787c1f72f273ee406b49`, commit padre `294729b2b95a35acee3cdd1a1f1546cad5dbd4c0`. La riga in lavorazione nel worktree `hardware` e il lock del lotto coincidono per proprietario, padre, perimetro e worktree. Autorizzazione di sola lettura.
- Manifest LCSC SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe`, PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`, PCB padre `dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0`. Il programma verifica tutti e tre gli hash. La geometria viene letta da una copia privata temporanea e l'hash del PCB viene ricontrollato.
- S = L402.2 su F.Cu (53,70 / 14,00), C = C1616.1 su B.Cu (49,02 / 16,00), T = tronco su F.Cu (45,60 / 18,70), in mm. Finestra x45–55 y13–19,5. C1616.2 è GND. Il valore CAD di C1616 è 100 nF / 10 V.
- DRC nativo salvato sul checkpoint, 121 segnalazioni `via_dangling`, 289 unioni aperte su 189 reti, 917 coppie di layout e quattro del selettore. Il programma legge le prove esistenti, controlla i conteggi e identifica entrambe le aperture GPU tramite coordinate e UUID. KiCad CLI e pcbnew assenti nell'ambiente, quindi nessuna nuova esecuzione nativa. Componenti, pad, piani, piste e vie conservano la stessa geometria e gli stessi riferimenti DDR.

## Geometria e ipotesi distinte

| Topologia | Alimentazione del carico | Ramo del condensatore | PTH esterno / interno nello scenario |
|---|---|---|---:|
| Via C1616 | S–C–T | C–T in comune col carico | 2 / 4 |
| Diretta | S–T | C–T in derivazione sul tronco | 1 / 4 |

Lo schermo verifica tutte e tre le corde su ciascuno dei quattro strati consentiti. Le lunghezze S–C, C–T e S–T sono 5,089, 4,357 e 9,365 mm. A passo massimo 50 µm, ogni combinazione corda/strato ha almeno un campione a distanza negativa dal bordo di un segmento estraneo, con pista di studio da 0,50 mm. Sul fronte i limitanti sono GND, GND e GND rispettivamente, e sul retro GND, VCCA_1V8 e GND. Su In2 sono +3V3_IO, EXP_GPIO0 e +3V3_IO. Su In3 sono EXP_SPI_CS0_N, PMIC_SDA ed EXP_SPI_CLK. Le tracce da 0,50 mm superano il minimo di progetto di 0,20 mm.

In1 copre tutti i centri campionati per F.Cu e In2. In4 copre 77/103 campioni di S–C, 89/89 di C–T e 161/189 di S–T per In3 e B.Cu. Il disco proiettato dell'antipad di studio (raggio 0,425 mm) ha zero sovrapposizioni campionate con segmenti LPDDR4 o +1V1_LPDDR4. Il margine minimo è 0,201 mm su S–C e S–T e 0,370 mm su C–T. È uno schermo sui segmenti rettilinei proiettati. La verifica di un sito PTH effettivo richiede pad, archi, fori, regole di clearance e analisi poligonale prima e dopo riempimento. Nessun sito PTH è stato promosso.

Sono parametrizzati rame esterno 35 µm, interno 17,5 µm e resistività 0,01724 Ω·mm²/m a 20 °C come nello studio storico. Ogni traversata usa foro nominale 0,20 mm, metallizzazione ipotetica 25 µm e sola lunghezza attiva del barilotto. Quote z F/In2/In3/B = 0/0,26/1,34/1,60 mm. L usa sensibilità ipotetiche di 0,35 nH/mm di pista e 0,8 nH/mm di barilotto, con ritorni In1 per F/In2 e In4 per In3/B. Discontinuità di piano, distanza del percorso GND, mutua e spreading possono cambiare L. I PTH nel modello rappresentano cambi di strato ideali senza quota di fuga aggiuntiva. Per il rame a valle si impiega il proxy aggregato storico di 38,393 mΩ di `soc-dual-inner-bulk-geometry.json`, privo di vie. Il proxy rappresenta lo scenario di studio ed è distinto dalla resistenza effettiva tronco–sfera.

## Cadute e limiti

Definire `R0` come proxy a valle, `ΔI` in A, `s` in A/ns, `Ceff` in nF, `h` come durata a gradino raggiunto in ns. `α` è la frazione del gradino fornita da C1616 nel modello. Per un gradino positivo con rampa lineare, il termine capacitivo è `1000 α ΔI (ΔI/(2s) + h) / Ceff` mV. A questo si aggiunge il termine serie ipotetico di C1616 e ritorno `α (25 ΔI + 0,5 s)` mV. I due termini e `ΔI R0` formano `D0`.

| Topologia | Caduta DC | Inviluppo incrementale in mV |
|---|---|---|
| Via C1616 | `Idc (R0 + Rsc + Rct)` | `D0 + (1−α)(ΔI Rsc + s Lsc) + ΔI Rct + s Lct` |
| Diretta | `Idc (R0 + Rst)` | `D0 + (1−α)(ΔI Rst + s Lst) + α(ΔI Rct + s Lct)` |

L'inviluppo somma contributi di modulo positivo e usa il picco induttivo della rampa anche con una pausa `h`. Per il caso diretto somma anche le perdite dei due rami paralleli. È una valutazione parametrica con ripartizione imposta, senza modello del controllo PMIC, del banco distribuito, della risonanza o della corrente di ritorno effettiva.

Dato il margine incrementale `B` in mV, lo spazio ammissibile è `Σ ki(ΔI Ri + s Li) ≤ B − D0` con `ki` dalla tabella. Per un raccordo, sottrarre il contributo dell'altro raccordo e tenere fisso `Li` o `Ri` prima di dividere per `ki ΔI` o `ki s`. Un coefficiente zero elimina il vincolo su quella variabile per quel caso, mentre un margine negativo indica budget esaurito. Applicare simultaneamente il vincolo DC e quello transitorio. Se il margine è misurato dal setpoint a vuoto, sottrarre la caduta DC prima di impostare `B`. Il codice consente di ricalcolare i massimi a ogni `ΔI, s, Ceff, h, α`. Per il confronto DC diretto serve `Rst < Rsc + Rct`. A parità di ramo C–T e per `α < 1`, il confronto incrementale favorisce la diretta se `ΔI Rst + s Lst < ΔI (Rsc + Rct) + s (Lsc + Lct)`.

Esempio con corrente iniziale 0,25 A, gradino 0,10 A a 0,005 A/ns, Ceff 75 nF, α = 0,5 e h = 0. I margini di 20 mV DC e 40 mV incrementali sono scenari. Il limite del SoC e il carico reale restano da confermare.

| Ipotesi | R dei due raccordi mΩ | L dei due raccordi nH | DC mV | Incremento mV |
|---|---|---|---:|---:|
| Esterna via C1616 | 6,575 / 5,854 | 3,061 / 2,805 | 12,705 | 12,693 |
| Esterna diretta | 9,226 / 5,854 | 3,278 / 2,805 | 11,905 | 12,526 |
| Interna via C1616 | 11,589 / 10,146 | 3,061 / 2,805 | 15,032 | 13,373 |
| Interna diretta | 18,959 / 10,146 | 3,694 / 2,805 | 14,338 | 13,229 |

| Ipotesi | R massimo DC mΩ | R massimo transitorio mΩ a L di prova | L massimo transitorio nH a R di prova |
|---|---|---|---|
| Esterna via C1616, SC / CT | 35,75 / 35,03 | 552,71 / 278,92 | 10925,85 / 5464,20 |
| Esterna diretta, ST / CT | 41,61 / senza vincolo DC | 558,70 / 555,32 | 10992,71 / 10992,23 |
| Interna via C1616, SC / CT | 31,46 / 30,02 | 544,13 / 276,42 | 10653,87 / 5328,21 |
| Interna diretta, ST / CT | 41,61 / senza vincolo DC | 554,38 / 545,57 | 10712,19 / 10711,31 |

I massimi individuali mantengono l'altro raccordo al valore di prova e rappresentano intercette condizionate. Con Ceff = 50 nF, α = 1, ΔI = 0,20 A a 0,01 A/ns e h = 10 ns, l'inviluppo è 93,88 mV nello scenario esterno e 94,74 mV in quello interno per entrambe le topologie. In questo caso il solo termine da scarica è 80 mV e nessun valore positivo di R o L può rispettare il budget incrementale di 40 mV.

## Riproduzione

Dalla cartella del report, con Python 3 e libreria standard.

```sh
python3 study.py | cmp comparison.json -
```

[Modello e schermi sul CAD](study.py) · [Dati e limiti per tutti gli scenari](comparison.json)
