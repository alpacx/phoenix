# TX1 da J1 a U6 attraverso C601 e C602

**163 aperture su 146 reti.** PCB SHA-256 `105a1786fe1b756c216adb70ff5ac413149dafc5d769c15f346ea5308ec6cd6b`. Il README di hardware in `5e3989091fad151dd4e7cd7d612d9584450a0ef0` adotta `layout-auto-165-9f18f0c2.json`, SHA-256 del file `d428bcfba3a8135891e61b2127dd8f6f4cd6ca7a9ac3d3bb86a69c5e0afb1c0a`. Padre TX1 lato J1 `9f18f0c2f3c543e36de91117718ed7bb16ad4ce53f9f9e124be5394d3526334b`.

Con TMPDIR impostata e PHOENIX_REGISTRY sul registro, dalla root eseguire

    bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-tx1-u7-uscita.sh

## Esito dopo riempimento e ricarica

Unite **U7.1–C601.2** e **U7.2–C602.2**. I gruppi includono rispettivamente J1.A2 e J1.A3. Restano distinti i lati in continua dei condensatori, con C601.1–U6.17 e C602.1–U6.16 confermati. Le partizioni dei 2.008 pad passano da 450 a 448 per questi soli collegamenti. Quattro tagli doppi e due singoli ripristinano esattamente i gruppi attesi. Verificati 1.045 collegamenti ereditati, due nuovi e 818 controlli locali su entrambi i disegni con le quattro coppie aggiuntive USB sul selettore. Le 121 firme via_dangling coincidono per UUID, posizione, tipo e gravità. Nel delta sono distinti gli spostamenti di marcatori aperti. Progetto, regole e librerie invariati.

U7 è a (11,445 · 17,625) sul fronte. I due fori a monte del clamp consentono di superare i pad NC. Sul retro il percorso passa a nord di R1104 e R1105 della variante USB. La scorciatoia a sud avrebbe intercettato la diagonale 59974ad, che il selettore sostituisce. Rimane quindi fissa la diagonale nativa. U19 sale a (18,09 · 13,425). C601 e C602 ruotano a 90° davanti al mux fisso. U14, U6, U9 e J1 restano fermi.

## Lunghezze e ritorni

Lunghezze degli assi in mm. Esclusi barilotti, interno dei dispositivi e derivazione al clamp dal totale principale.

| Tratto | P | N |
| --- | ---: | ---: |
| J1 alla prima via | 3,001051 | 3,001051 |
| Derivazione a U7 | 0,656924 | 0,656924 |
| B.Cu fra le due via | 13,986641 | 14,166280 |
| Rientro F.Cu al condensatore | 1,778828 | 1,599188 |
| J1 al pad 2 | 18,766519 | 18,766519 |
| Pad 1 al mux | 1,268848 | 1,268848 |
| Somma principale | 20,035367 | 20,035368 |

Due transizioni F–B–F per linea con via 0,45/0,20 mm. La differenza fra i percorsi sul retro, 0,180 mm, si compensa sul fronte. Rame aggiunto sulla coppia da 0,20 mm. Gap minimo fra piste di TX1 pari a 0,250 sul fronte e 0,260 sul retro, lato mux 0,200. L'accoppiamento varia nelle curve e nella compensazione a nord. I raggi verificati per erosione sono 99 µm su ogni tratto.

Le due vie GND già presenti a U7 e U19 sono riposate. Due nuove cuciture portano i ritorni comuni a 309. Nessuna via di segnale preesistente si allontana dal ritorno più vicino. Le distanze delle transizioni P dalla massa sono 1,349 e 1,302 mm, quelle N 0,683 e 1,652 mm. Su ciascuno dei due piani, sempre in un pezzo, 2,074045 mm² persi e 0,112245 recuperati. Nessuna scopertura oltre gli antipad propri sui cambi e sui 23 oggetti intersecati dalla perdita. Verificate anche le proiezioni di tutti i tratti e pad TX1 sulla variante USB, insieme a quelle dei nuovi percorsi ausiliari.

## Dipendenze e margini residui

* USB_MAIN_ENABLE attraversa In3 con una via in più e si allunga di 1,885 mm complessivi, ritorno a 0,720 mm dalla nuova via. CC1 si accorcia di 0,252 mm. USB_CURRENT_OK si allunga di 0,793 mm e AON_READY di 0,105 mm.
* La nuova posizione di U19 allunga il collegamento al bypass C1107. Aggiunti complessivamente 1,523 mm sulla rete AON. Raccordi da 0,35 sul fronte e 0,30 sul retro, raggi di erosione di 174 e 149 µm. C1668 e C1676 conservano ciascuno un ritorno locale da 0,30. Su 18 inviluppi di riserva MAC il minimo residuo verso i cambi è 14 µm oltre la regola.
* Sui Gerber il margine aggiuntivo è nullo ai passi fissi del mux e di U7. Restano 6,923 µm vicino al raccordo di massa U7 e 9,495 µm fra CC1 e RX1_N. Minimo courtyard 27,183 µm fra C602 e U6. Per i dieci nuovi fori inclusi tre spostamenti, Excellon lascia almeno 218,46 µm tra fori e 84,49 µm verso i pad oltre i limiti applicati. Minimo foro verso rame sui piani circa 0,499 µm oltre la regola, anelli di almeno 125 µm.

Il candidato chiude il tratto TX1 fino al mux. RX1 e la prosecuzione di RX2 restano aperte. Restano da qualificare impedenza e skew elettrico sullo stack reale, via e stub di protezione, ESD, loop di bypass di U19, corrente, CAM e assemblaggio. Nessuna dichiarazione di producibilità.

[Manifest](manifest.json) · [Connettività](verifica.json) · [Delta DRC](drc-delta.json) · [Selettore](selector.json) · [Geometria, Gerber e fori](margini.json)
