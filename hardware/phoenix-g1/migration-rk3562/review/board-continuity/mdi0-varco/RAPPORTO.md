# MDI0 fra PHY, protezione e presa

**138 → 136 aperture, 127 → 125 reti.** PCB SHA-256 `80528f3d0a519ab5bd55c008afc196d09cd1952e4defb957f989181770d7e513`. Padre `d25-tangente`, SHA-256 `21b444d10cd7a3a9c2a639ca0fc746a93a1f529228344b7c6df00a6d8fc0ac0a`, dal registro `4e841117c5b8d345f31517538a9e5f549ef14e50`. Manifest `layout-auto-138-21b444d1.json`, SHA-256 `49a59be6b89e94422e956e9ce67f60715c8b5a7b1ce042dc23a015004be53be8`.

Dalla radice con TMPDIR impostata eseguire

    PHOENIX_REGISTRY=$HOME/.local/state/phoenix-queue/repo bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-mdi0-varco.sh

Il replay estrae padre e librerie dai riferimenti storici. Ricostruisce le modifiche di actions.json in µm, ricarica dopo il refill e confronta i risultati. Il riferimento USB è il selettore alternativo su copia.

## Rame

Piste da 0,20 mm sul fronte, In2 a nord della riserva H8105 e retro. Due PTH da 0,45/0,20 mm per polarità. Le lunghezze in mm sono ricostruite sui segmenti ricaricati, da centro a centro, esclusi i barilotti.

| Tratto | P · U5.1, U22.1, J2.P2 | N · U5.2, U22.2, J2.P3 |
|---|---:|---:|
| Fronte | 0,753294 | 1,638195 |
| In2 | 18,029329 | 16,989624 |
| Dal via posteriore alla derivazione | 0,555167 | 0,709972 |
| Derivazione a U22 | 0,577000 | 0,577000 |
| Dalla derivazione a J2 | 6,436864 | 6,436864 |
| PHY fino a J2 | 25,774654 | 25,774654 |
| PHY fino a U22 | 19,914790 | 19,914790 |
| Distanze dalla via di massa comune più vicina | 1,976 e 0,763 | 1,205 e 1,022 |

Le due curve In2 di MDI2 traslate di 145 µm lasciano passare I2C0_SDA. Lunghezze per strato di MDI1, MDI2 e MDI3 conservate. U22, Y2002, U5 e la via nel pad esposto U5.41 rimangono fermi. Cambiano le posizioni di C512 e R514. PHY_XIN si accorcia di 3,257 mm, PHY_XOUT di 0,172, ETH_MDC di 0,599. I2C0_SDA cresce di 1,972 mm, PHY_TXD2 di 0,145. Altre differenze in margini.json.

Il ramo da 1,55 mm su In3 si divide sotto U5.41. Le vie da 0,60/0,30 mm di U5.3 ricevono i raccordi da 0,75 e 0,60 mm. Sul 3,3 V le due estremità larghe 1,05 mm arrivano sulle forature a C516 e U5.11 con sovrapposizioni geometriche di 133 e 177 µm al foro. Raccordi ai centri da 0,60 mm, connessione interna da 0,20 mm, ponte posteriore da 0,60 mm. Soppressi anelli inutilizzati di 50efa110 e 8ee66fc4. Confermata su entrambe le alimentazioni la continuità con ciascuna via singolarmente rimossa e l'isolamento al taglio doppio, mantenendo il condensatore al pin. Il taglio della via di C518 separa U5.40. Vedere tagli.json.

## Controlli e margini residui

- 2.008 pad, 423 → 421 gruppi. Le sole fusioni sono le due polarità. Quattro tagli doppi ripristinano la partizione iniziale, otto singoli lasciano chiusa l'altra linea. I due tagli ai clamp mantengono il PHY collegato alla presa. 1.072 coppie pregresse e due nuove, 2.224 verifiche di continuità complessive e quattro controlli USB. Le 121 firme via_dangling restano identiche per tipo, gravità, UUID e posizione. Delta completo in drc-delta.json. Invariati progetto, regole, librerie e riserve di terzi.
- In1 e In4 con un solo contorno ciascuno, 321 → 322 vie GND comuni. Nuova via presso J2 a (71,164569 · 24,335821). Per piano 3,629776 mm² sottratti e 2,145686 recuperati. Tutte le 54 intersezioni con le perdite sono coperte fuori dagli antipad propri. Per ciascuna configurazione 433 proiezioni verificate, incluse tutte e quattro le coppie MDI, con eccezioni locali per singolo foro della stessa rete e rispettivo pad J2. Fra le nove distanze di ritorno aumentate, il massimo è 2,148 mm su MDC. L'aumento maggiore è sul 3,3 V da 1,140 a 1,978 mm. Elenco e limiti per UUID in margini.json.
- 62 percorsi verificati per erosione, raggio 99 µm su ogni tratto MDI0. Residuo sul cerchio H8105 da 2,711 mm pari a 8,164 µm su N, 412,113 su P e minimo di circa 3 µm sull'insieme. Minimo tra courtyard 127 µm. Residuo Gerber oltre 200 µm fra piste e rame estraneo anche nullo al passo di U5 e sul retro, almeno 2,994 µm sulle nuove piste In2 di MDI0. Margine rispetto ai fori estranei sulle modifiche da 3,464 µm. Rimangono 2,873 µm fra fori oltre regola, 3 µm verso i land, 25 µm oltre 100 sull'anello nominale e circa 0,499 µm sui piani. Dettagli per oggetto in margini.json e vincoli.json.

Restano da qualificare tolleranze CAM, accoppiamento, impedenza, velocità sui diversi strati, ritardo differenziale, ESD, corrente, risposta dei bypass, quarzi e temperatura. I valori geometrici da soli non autorizzano la produzione.
