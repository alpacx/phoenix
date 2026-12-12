# RXD0 con due file sfalsate su U5

Da `layout-auto-190-5d8c711e.json` al commit `d1f9e5aa6b53`. SHA-256 manifest `325ea063cf4bbf83e10461897d8ed4a138d93ab1c32c3f82a9479eb06e9f279b`, PCB padre `5d8c711ec1729b7ee4825fe91e65834c6c695e120fadcee4c14fd2d717c336e9`, candidato `2fcdfda26e6a596c844cad0663ea48ad7abae666703e2308599ebf8758e42fbd`.

U5.25 si unisce a R507.2 e R526.1 passando da F a B presso (63,168 / 27,188). La nuova via di massa a (63,798 / 27,045) collega i piani In1 e In4. Sei PTH traslate, due nuove, tutte da 450/200 µm. Il varco richiede di distribuire i segnali del PHY, le alimentazioni e i ritorni di entrambi i lati. R2010 va in verticale. C2003 e L2001 si spostano verso ovest di 85 e 90 µm. Le piazzole dei chip, le interfacce e le riserve restano ferme.

Restano **189 aperture su 165 reti**. Si chiude il lato PHY del bus RX. Restano da completare le tratte verso il MAC. La somma planare delle piste di ciascuna rete, comprese le diramazioni di strap ed escluse le vie, è in mm.

| Rete | Padre | Candidato |
|---|---:|---:|
| PHY_RXD0 | 1,197 parziale | 6,735 |
| PHY_RXD1 | 7,144 | 6,070 |
| PHY_RXD2 | 4,068 | 4,101 |
| PHY_RXD3 | 2,213 | 2,266 |
| PHY_RXCLK | 5,001 | 5,534 |
| PHY_RXDV_CRS | 2,739 | 3,973 |
| WIFI_D0 | 2,213 | 1,695 |
| WIFI_BUCK_SW | 3,817 | 3,575 |

## Verifiche e margini

- Copia riempita e ricaricata, unica fusione dichiarata. 1.020 coppie precedenti, una nuova, 131 controlli locali e 151 di banco, 1.303 prove. Le 46 coppie mirate passano anche sul padre. Quattro prove USB sul combinato. Tutte le 121 firme ereditate per tipo, gravità, UUID e XY, nessuna aggiunta o rimozione. Invariati progetto, regole e tabella delle librerie.
- 301 masse comuni, una in più. Nessun aumento della distanza alla massa più vicina per le 486 vie non GND pregresse. RXD0 dista 0,646 mm, RXD1 scende da 0,655 a 0,582 mm, RXCLK da 0,669 a 0,655 mm. R522 e R523 tornano alla PTH di massa sotto U5. Un solo contorno GND per piano, saldo −0,243 mm² ciascuno. Nessuna perdita sul rame di reti estranee. Sull'apertura condivisa delle quattro vie RX il verificatore limita l'esenzione di ciascun segnale alla propria foratura con isolamento, fino a 355 µm di raggio compreso l'errore di plot. Sui doppietti di potenza controlla gli UUID e il perimetro del foro nel piano.
- 29 prove di sezione mediante erosione. Raggi 99 µm sui segnali e ritorni da 200 µm, 124 µm sui rami IO, 149 µm sui tratti di ritorno da 300 µm, 174 µm su C514.1, 249 µm su SW e ritorno C2003, 299 µm su OUT, 524 e 774 µm sulle dorsali PHY da 1,05 e 1,55 mm.
- Nei Gerber X2 undici tratti di lancio al passo di U5 conservano 200 µm esatti, **residuo zero**. Minimo altrove sulle piste modificate 1,603 µm oltre 200. Sui pad mossi 3,675 µm oltre 200. Pista–foro 256,397 µm, pad–foro estraneo 260 µm. Sul fronte il ramo +3V3_PHY vicino alla via IO passa da 249,575 µm in prova a 257,208 µm dopo correzione. La guardia foro–pad della stessa rete è 100 µm. Su **C514.1** si misurano 100,189 µm, residuo di soli **0,189 µm**. Cercare maggiore spazio avvicinandosi al limite di J2 nella prossima posa. Cortili separati di almeno 8 µm.
- Sulle otto PTH toccate i residui minimi sono 1,853 µm fra anello e rame di altra rete, 5 µm fra foro e rame estraneo, 132,025 µm fra fori. Anello nominale 125 µm sugli strati attivi. La nuova massa utilizza solo i due piani.

Replay dalla root con TMPDIR impostata e il commit storico nel registro mediante `bash hardware/phoenix-g1/migration-rk3562/review/board-continuity/replay-phy-rxd0-dual.sh`. Geometrie, fori, lunghezze e residui per UUID in `margini.json`, con Y invertita su plot ed Excellon. Restano da qualificare ritorni e tempi del bus completo, SI/PI, EMI del convertitore, impedenze, maschere, CAM e tolleranze di processo. Il controllo CAD non abilita la produzione.
