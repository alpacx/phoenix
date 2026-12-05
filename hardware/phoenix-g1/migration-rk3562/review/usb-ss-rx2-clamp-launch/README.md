# USB-SS-RX2-CLAMP-LAUNCH

Lotto di analisi in sola lettura. Il passaggio sui pad di U8 offre il margine di riflessione maggiore fra le geometrie confrontate. Con U8 nella posa attuale e la sua capacità tipica di 0,80 pF per linea, nessuna delle tre geometrie supera lo screening su entrambi gli stackup. Una derivazione corta consuma altro margine di capacità. Il parametro che decide se conservare la posa nel modello è la capacità effettiva del lancio, inclusi pad e package, a condizione di poter assicurare il riferimento In1 e la simmetria delle transizioni. [Scheda tecnica TI TPD4EUSB30, DQA](https://www.ti.com/lit/ds/symlink/tpd4eusb30.pdf)

## Prenotazione e checkpoint

La riga del BACKLOG nel worktree hardware e il lock del lotto corrispondono a `phoenix-server`, al branch `feature/usb-ss-rx2-clamp-launch` e al padre `160b1e1968c6b22f80078cc87ea72526a7d75748`. Il commit di prenotazione è `6d11bda4393d77112983cee4749f4f29f72676ae`. Il manifest LCSC ha SHA-256 `f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe` e il PCB `8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255`. Il checkout iniziale era pulito e il file di risposta parziale del lotto era vuoto.

Nella copia privata sono stati verificati coordinate e UUID dei quattro raccordi del DRC salvato, tutti su F.Cu.

| Rete | J1 → U8 | U8 → U6 |
|---|---|---|
| USB_RX2_P | J1.A11 (7,94 / 22,50) → U8.4 (11,50 / 26,40) | U8.4 → U6.19 (17,60 / 18,80) |
| USB_RX2_N | J1.A10 (7,94 / 22,00) → U8.5 (12,00 / 26,40) | U8.5 → U6.18 (18,00 / 18,80) |

Zero chiusure CAD. Le quattro aperture rientrano nelle 289 del checkpoint. Gli artefatti del padre riportano 121 segnalazioni `via_dangling`, 917 coppie layout e quattro coppie del selettore USB. Lo script riconcilia questi dati con l'hash del PCB. KiCad e pcbnew non sono disponibili sul worker per rieseguire DRC e continuità native. Il lotto usa le verifiche salvate del checkpoint invariato.

## Modello

Polilinee ipotetiche in x7–19, y18–27 mm. `through` collega ciascun pad J1 al rispettivo pad U8 e poi al pad U6 in serie, con due tratti In2 e quattro PTH per polarità. `tee_direct` e `tee_near_clamp` collegano J1 a U6 con due PTH per polarità e un terzo PTH sulla derivazione fra il T su In2 e il pad U8 su F.Cu. Le due derivazioni misurano rispettivamente circa 4,08 e 0,70 mm nel caso pareggiato. Nel modello entrambi i pad U8 sono sempre connessi al rispettivo tronco. Le polilinee forniscono lunghezze e punti di campionamento, con quote teoriche di compensazione calcolate portando ogni sezione alla lunghezza della polarità più lunga.

Si usano piste da 0,20 mm, gap di coppia da 0,25 mm e diametro/foro PTH nominale da 0,60/0,30 mm come da progetto. Le impedenze e le velocità vengono dal [modello locale dei due stackup](../../experiments/phy-power-parallel/usb-ddr-stack-simulation.json). È un modello planare con In1 come riferimento adiacente selezionato e la condizione al contorno lontana ereditata dal calcolo locale. La cascata ABCD è lossless e approssima ogni polarità con la metà dell'impedenza differenziale della sezione. Le porte hanno 45 Ω per linea. Ogni PTH usa 0,30 nH in serie, 0,10 pF in parallelo e una coda aperta da 60 Ω a 7 ps/mm. La lunghezza nominale della coda è lo spessore PCB da 1,6 mm meno i dielettrici F.Cu–In2. Il clamp è un carico capacitivo per linea con 0,10 pF di land aggiunti. I valori parassiti del lancio sono ipotesi e non derivano da estrazione 3D.

La perdita di ritorno è il minimo di −20 log₁₀ |Sdd| alle due porte. La conversione è il massimo di 20 log₁₀ |Scd| in riflessione ai due estremi e in trasmissione. Lo skew è la differenza di ritardo di gruppo P−N del trasferimento, dalla derivata della fase. La scansione va da 5 MHz a 2,5 GHz a passi di 5 MHz. Limiti di screening scelti per il lotto pari a 12 dB minimi di perdita di ritorno, −25 dB massimi di conversione e 10 ps massimi di skew assoluto. Confronti alle porte locali, senza modello del connettore o mux, perdite, accoppiamento fra polarità al lancio, induttanza comune di massa o scarica ESD. Il CSV riporta le curve e il JSON riporta geometrie, ipotesi, peggiori valori e limiti.

## Confronto e limiti

I valori seguenti sono i peggiori in banda con capacità tipica di U8, sezioni pareggiate e perturbazione simultanea di 0,05 nH P−N per transizione, 3 ps aggiunti alla linea P e 0,05 pF P−N sul clamp.

| Stackup | Topologia | Perdita di ritorno min. | Conversione max. | Skew ass. max. |
|---|---|---:|---:|---:|
| 3313 | Passaggio sui pad | 10,20 dB | −25,98 dB | 7,03 ps |
| 3313 | T diretto | 3,90 dB | −24,40 dB | 11,48 ps |
| 3313 | T presso U8 | 9,00 dB | −26,64 dB | 7,72 ps |
| 7628 | Passaggio sui pad | 10,45 dB | −26,02 dB | 6,96 ps |
| 7628 | T diretto | 3,78 dB | −24,04 dB | 12,73 ps |
| 7628 | T presso U8 | 8,36 dB | −26,77 dB | 7,43 ps |

Limiti verificati una variabile alla volta con sezioni pareggiate. C è la capacità del solo clamp a geometria fissa. I limiti di ramo partono da 0 mm e mantengono il PTH del ramo, dove presente. ΔL è l'asimmetria P−N coerente a ogni PTH con il ramo nominale. 0,35 pF è un riferimento per leggere la sensibilità lontano dal limite di riflessione.

| Stackup | Topologia | C a geometria fissa | Ramo max. con 0,35 pF | ΔL max. con 0,35 pF | Ritardo P extra max. con 0,35 pF |
|---|---|---:|---:|---:|---:|
| 3313 | Passaggio sui pad | 0,637 pF | 0 mm per topologia | 0,159 nH | 7,24 ps |
| 3313 | T diretto | 0,014 pF | 1,829 mm | Geometria fuori soglia | Geometria fuori soglia |
| 3313 | T presso U8 | 0,557 pF | 1,971 mm | 0,260 nH | 7,26 ps |
| 7628 | Passaggio sui pad | 0,662 pF | 0 mm per topologia | 0,160 nH | 7,23 ps |
| 7628 | T diretto | 0,080 pF | 1,736 mm | Geometria fuori soglia | Geometria fuori soglia |
| 7628 | T presso U8 | 0,490 pF | 1,792 mm | 0,259 nH | 7,30 ps |

A 0,80 pF nessuna geometria ha un margine di asimmetria secondo le tre soglie congiunte. Anche a ramo da 0 mm, con il PTH ancora presente, i T ammettono al massimo 0,579–0,679 pF secondo geometria e stack. I valori limite riportano la prima uscita dalla finestra di screening campionata. Sono condizionati da impedenza, posizione del T, modello del PTH e lunghezze. Le tolleranze della tabella non costituiscono un budget simultaneo.

Con la perturbazione simultanea, il limite del passaggio sui pad resta 0,637 pF sul 3313 e 0,662 pF sul 7628, arrotondato al millesimo. Un carico ipotetico di 0,50 pF lascia rispettivamente 13,92 e 14,34 dB di perdita di ritorno sul passaggio attraverso i pad, con conversione sotto −25 dB e skew sotto 7 ps. Lo stesso carico sul T presso U8 dà 12,88 dB sul 3313 e 11,85 dB sul 7628. La prova a 0,50 pF verifica la sensibilità del modello e non implica una sostituzione di U8.

La proiezione delle linee centrali sul riempimento GND di In1 salvato ha trovato campioni scoperti in tutte e tre le geometrie. Sul passaggio attraverso i pad sono 118 su 645, sul T diretto 67 su 613, sul T corto 108 su 626. I conteggi includono i terminali condivisi fra segmenti. La proiezione usa solo il riempimento salvato, senza aperture di nuove vie e senza simulare la distribuzione della corrente di ritorno. Il passaggio sui pad è quindi la prima topologia da verificare se si torna sul corridoio con un limite di capacità compatibile e accesso a un ritorno continuo. Per autorizzare il layout restano da verificare geometrie instradabili, discontinuità di ritorno ed estrazione dei lanci sulle due costruzioni.

## Riproduzione

Dalla radice del repository, con Python 3.10+ e libreria standard.

```sh
lot=hardware/phoenix-g1/migration-rk3562/review/usb-ss-rx2-clamp-launch
out=$(mktemp -d)
python3 "$lot/screen.py" "$out"
cmp "$out/screen.json" "$lot/screen.json"
cmp "$out/frequency.csv" "$lot/frequency.csv"
```
